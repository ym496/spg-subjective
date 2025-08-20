document.addEventListener('DOMContentLoaded', function() {
    const mainView = document.getElementById('main-view');
    const historyDetailView = document.getElementById('history-detail-view');
    const backToMainBtn = document.getElementById('back-to-main-btn');

    const form = document.getElementById('submission-form');
    const submitBtn = document.getElementById('submit-btn');
    const questionInput = document.getElementById('question');
    const answerInput = document.getElementById('user-answer');
    const wordCountDisplay = document.getElementById('word-count');

    const outputSection = document.getElementById('output-section');
    const loader = document.getElementById('loader');
    const feedbackContent = document.getElementById('feedback-content');

    const loadHistoryBtn = document.getElementById('load-history-btn');
    const historyList = document.getElementById('history-list');

    const historyDetailQuestion = document.getElementById('history-detail-question');
    const historyDetailAnswer = document.getElementById('history-detail-answer');
    const historyDetailFeedback = document.getElementById('history-detail-feedback');

    let submissionHistory = [];

    answerInput.addEventListener('input', () => {
        const words = answerInput.value.trim().split(/\s+/).filter(word => word.length > 0);
        wordCountDisplay.textContent = `${words.length} words`;
    });

    form.addEventListener('submit', async function(event) {
        event.preventDefault();
        const question = questionInput.value.trim();
        const answer = answerInput.value.trim();

        if (!question || !answer) {
            alert('Please fill in both the question and your answer.');
            return;
        }

        outputSection.style.display = 'block';
        feedbackContent.innerHTML = '';
        loader.style.display = 'block';
        submitBtn.disabled = true;
        submitBtn.textContent = 'Evaluating...';

        try {
            const response = await fetch('/evaluate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ question, answer })
            });

            const result = await response.json();

            if (response.ok) {
                feedbackContent.innerHTML = marked.parse(result.feedback);
            } else {
                feedbackContent.innerHTML = `<p style="color: red;">Error: ${result.error}</p>`;
            }

        } catch (error) {
            console.error("Fetch error:", error);
            feedbackContent.innerHTML = `<p style="color: red;">A network error occurred. Please check the console and ensure the server is running.</p>`;
        } finally {
            loader.style.display = 'none';
            submitBtn.disabled = false;
            submitBtn.textContent = 'Evaluate My Answer';
        }
    });

    loadHistoryBtn.addEventListener('click', async function() {
        historyList.innerHTML = 'Loading history...';
        try {
            const response = await fetch('/history');
            submissionHistory = await response.json(); // Store data in global variable
            
            if (submissionHistory.length === 0) {
                historyList.innerHTML = '<p>No past submissions found.</p>';
                return;
            }

            let html = '<ul>';
            submissionHistory.forEach((item, index) => {
                const title = item.question.length > 80 ? item.question.substring(0, 80) + '...' : item.question;
                html += `<li><button class="history-title-btn" data-index="${index}">${escapeHtml(title)}</button></li>`;
            });
            html += '</ul>';
            historyList.innerHTML = html;

        } catch (error) {
            console.error("History fetch error:", error);
            historyList.innerHTML = '<p style="color: red;">Failed to load history.</p>';
        }
    });

    historyList.addEventListener('click', function(event) {
        if (event.target && event.target.matches('button.history-title-btn')) {
            const index = event.target.dataset.index;
            displayHistoryItem(index);
        }
    });

    backToMainBtn.addEventListener('click', function() {
        historyDetailView.style.display = 'none';
        mainView.style.display = 'block';
    });


    function displayHistoryItem(index) {
        const item = submissionHistory[index];
        if (!item) return;

        historyDetailQuestion.textContent = item.question;
        historyDetailAnswer.textContent = item.user_answer;
        historyDetailFeedback.innerHTML = marked.parse(item.ai_feedback);

        mainView.style.display = 'none';
        historyDetailView.style.display = 'block';
    }

    function escapeHtml(unsafe) {
        return unsafe
             .replace(/&/g, "&amp;")
             .replace(/</g, "&lt;")
             .replace(/>/g, "&gt;")
             .replace(/"/g, "&quot;")
             .replace(/'/g, "&#039;");
    }
});
