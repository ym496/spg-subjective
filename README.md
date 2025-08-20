# SPG Subjective Practice
This tool works by first processing SPG course's [notes](https://drive.google.com/drive/folders/1s2c-FnVG0JwjEt0hufk1CI6s5B7cJVAy) and converting them into a searchable vector store. When you submit an answer, the application finds the most relevant information from this store. It then uses that specific context to provide a highly accurate evaluation and generate a model answer grounded in the course material.

## demo

![app demo](./assets/demo.gif)

## Setup and Installation

### 1\. Clone the Repository

```bash
git clone git@github.com:ym496/spg-subjective.git 
cd spg-subjective 
```

### 2\. Create and Activate a Virtual Environment

  - On macOS/Linux:
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
  - On Windows:
    ```bash
    python -m venv venv
    venv\Scripts\activate
    ```

### 3\. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4\. Set Up Your API Key

1.  Get your Google Gemini API key from [Google AI Studio](https://aistudio.google.com/).
2.  Open the `app.py` file.
3.  Find the line `GOOGLE_API_KEY = "YOUR_GOOGLE_API_KEY"` and replace the placeholder with your actual key.

## Run the Application

```
python app.py
```
