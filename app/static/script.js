const API_BASE = "";

let sessionId = null;
let currentQuestionId = null;
let questionsAnsweredCount = 0;
const MAX_QUESTIONS_BEFORE_PLAN = 10;

// DOM Elements
const screens = {
    start: document.getElementById('start-screen'),
    question: document.getElementById('question-screen'),
    feedback: document.getElementById('feedback-screen'),
    plan: document.getElementById('plan-screen')
};

// Start Assessment
document.getElementById('btn-start').addEventListener('click', async () => {
    const studentId = document.getElementById('student-id').value.trim() || 'Anonymous';

    // Switch to loading state
    const btn = document.getElementById('btn-start');
    btn.innerHTML = "Connecting...";
    btn.classList.add('loading');

    try {
        const res = await fetch(`${API_BASE}/assessment/start-session`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(studentId)
        });
        const data = await res.json();
        sessionId = data._id;

        loadNextQuestion();
    } catch (e) {
        alert("Server connection failed. Is the backend running?");
        btn.innerHTML = "Start Assessment";
    }
});

function switchScreen(screenName) {
    const header = document.querySelector('.header');
    if (screenName === 'start') {
        header.style.display = 'block';
    } else {
        header.style.display = 'none';
    }

    Object.values(screens).forEach(screen => {
        screen.classList.remove('active');
        setTimeout(() => screen.classList.add('hidden'), 400); // Wait for transition
    });

    setTimeout(() => {
        screens[screenName].classList.remove('hidden');
        // Force reflow
        void screens[screenName].offsetWidth;
        screens[screenName].classList.add('active');
    }, 400);
}

async function loadNextQuestion() {
    try {
        const res = await fetch(`${API_BASE}/assessment/next-question/${sessionId}`);
        if (res.status === 404) {
            alert("No more questions available in the database!");
            return showPlanScreen();
        }
        const q = await res.json();
        currentQuestionId = q._id;

        // Populate DOM
        document.getElementById('topic-badge').innerText = q.topic;
        document.getElementById('difficulty-badge').innerText = `Difficulty: ${q.difficulty.toFixed(2)}`;
        document.getElementById('question-counter').innerText = `Question ${questionsAnsweredCount + 1} of ${MAX_QUESTIONS_BEFORE_PLAN}`;
        document.getElementById('question-text').innerText = q.text;

        const optsContainer = document.getElementById('options-container');
        optsContainer.innerHTML = '';

        q.options.forEach(opt => {
            const btn = document.createElement('button');
            btn.className = 'option-btn';
            btn.innerText = opt;
            btn.onclick = () => submitAnswer(opt);
            optsContainer.appendChild(btn);
        });

        // Update Progress
        const percent = ((questionsAnsweredCount) / MAX_QUESTIONS_BEFORE_PLAN) * 100;
        document.getElementById('progress-fill').style.width = `${Math.min(percent, 100)}%`;

        switchScreen('question');
    } catch (e) {
        console.error(e);
    }
}

async function submitAnswer(answer) {
    // Disable buttons
    document.querySelectorAll('.option-btn').forEach(b => b.disabled = true);

    try {
        const res = await fetch(`${API_BASE}/assessment/submit-answer/${sessionId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ question_id: currentQuestionId, student_answer: answer })
        });
        const result = await res.json();
        questionsAnsweredCount++;

        showFeedback(result);
    } catch (e) {
        console.error(e);
    }
}

function showFeedback(result) {
    const icon = document.getElementById('feedback-icon');
    const title = document.getElementById('feedback-title');
    const msg = document.getElementById('feedback-msg');

    if (result.is_correct) {
        icon.innerText = "✓";
        icon.className = "status-icon correct";
        title.innerText = "Correct!";
        msg.innerText = "Great job! The IRS Engine is adjusting to give you a harder challenge.";
    } else {
        icon.innerText = "✗";
        icon.className = "status-icon incorrect";
        title.innerText = "Incorrect!";
        msg.innerHTML = `The correct answer was <b>${result.correct_answer}</b>.<br>The Item Response Theory engine will adjust to an easier question.`;
    }

    document.getElementById('ability-score').innerText = `${result.new_ability.toFixed(3)} / 1.00`;

    const btnNext = document.getElementById('btn-next');
    const btnFinish = document.getElementById('btn-finish');

    // Always show finish button. Hide Next button if max reached.
    if (questionsAnsweredCount >= MAX_QUESTIONS_BEFORE_PLAN) {
        btnNext.classList.add('hidden');
    } else {
        btnNext.classList.remove('hidden');
    }

    switchScreen('feedback');
}

document.getElementById('btn-next').addEventListener('click', loadNextQuestion);
document.getElementById('btn-finish').addEventListener('click', showPlanScreen);
document.getElementById('btn-early-finish').addEventListener('click', showPlanScreen);

async function showPlanScreen() {
    switchScreen('plan');
    const planContent = document.getElementById('plan-content');
    planContent.innerHTML = "<div style='text-align:center;'>Fetching AI study plan from LLM...<br><br><small>(GPT is diagnosing your weaknesses)</small></div>";

    try {
        const res = await fetch(`${API_BASE}/insights/study-plan/${sessionId}`);
        const data = await res.json();

        if (data.plan) {
            // Render markdown using marked.js
            planContent.innerHTML = marked.parse(data.plan);
        } else if (data.message) {
            planContent.innerHTML = `<p>${data.message}</p>`;
        } else {
            planContent.innerHTML = `<p>${data.error}</p>`;
        }
    } catch (e) {
        planContent.innerHTML = "Error loading intelligence plan.";
    }
}
