import os
from dotenv import load_dotenv
from flask import Flask, request, jsonify, render_template
import google.generativeai as genai
from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.prompts import PromptTemplate
import sqlite3

load_dotenv()
GOOGLE_API_KEY = os.getenv('API_KEY') 
genai.configure(api_key=GOOGLE_API_KEY)

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('history.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            user_answer TEXT NOT NULL,
            ai_feedback TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def create_vector_store():
    embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001", google_api_key=GOOGLE_API_KEY)

    if os.path.exists("vector_store.pkl"):
        print("Vector store already exists. Loading...")
        return FAISS.load_local("vector_store.pkl", embeddings, allow_dangerous_deserialization=True)

    print("Creating new vector store from PDFs...")
    loader = PyPDFDirectoryLoader("notes")
    documents = loader.load()
    
    if not documents:
        raise ValueError("No PDF documents found in the 'course_notes' directory.")

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    docs = text_splitter.split_documents(documents)
    
    vector_store = FAISS.from_documents(docs, embedding=embeddings)
    
    vector_store.save_local("vector_store.pkl")
    print("Vector store created and saved.")
    return vector_store

vector_store = create_vector_store()

prompt_template = """
You are an expert examiner for a 'Strategic Professional Development' course. 
Your task is to evaluate a student's answer based on the provided course material.

**Course Context (from the notes):**
{context}

**Question:**
{question}

**Student's Answer:**
{user_answer}

---

**Instructions for Evaluation:**

1.  **Grade:** Assign a score out of 10.
2.  **Review:** Provide a detailed review of the student's answer. Point out specific strengths and weaknesses. Be constructive.
3.  **Mistakes & Omissions:** Clearly list what the student got wrong or missed, referencing the course context.
4.  **Improved Answer:** Write a better, more comprehensive answer (in the number of words asked in the question) that a top-scoring student would provide, based *only* on the provided course context.

Format your entire response in Markdown.
"""
prompt = PromptTemplate(template=prompt_template, input_variables=["context", "question", "user_answer"])
model = genai.GenerativeModel('gemini-1.5-flash')


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/evaluate', methods=['POST'])
def evaluate():
    data = request.json
    question = data.get('question')
    user_answer = data.get('answer')

    if not question or not user_answer:
        return jsonify({'error': 'Question and answer are required.'}), 400

    try:
        retriever = vector_store.as_retriever()
        relevant_docs = retriever.invoke(question)
        context = "\n".join([doc.page_content for doc in relevant_docs])

        formatted_prompt = prompt.format(context=context, question=question, user_answer=user_answer)
        
        response = model.generate_content(formatted_prompt)
        ai_feedback = response.text

        conn = sqlite3.connect('history.db')
        c = conn.cursor()
        c.execute("INSERT INTO submissions (question, user_answer, ai_feedback) VALUES (?, ?, ?)",
                  (question, user_answer, ai_feedback))
        conn.commit()
        conn.close()

        return jsonify({'feedback': ai_feedback})

    except Exception as e:
        print(f"An error occurred: {e}")
        return jsonify({'error': 'An error occurred while processing your request.'}), 500

@app.route('/history', methods=['GET'])
def history():
    conn = sqlite3.connect('history.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM submissions ORDER BY timestamp DESC")
    submissions = [dict(row) for row in c.fetchall()]
    conn.close()
    return jsonify(submissions)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
