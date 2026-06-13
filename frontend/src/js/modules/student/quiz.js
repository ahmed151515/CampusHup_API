console.log("START QUIZ PAGE");

const params = new URLSearchParams(window.location.search);
const quizId = params.get("id");
const subject = params.get("subject");

const session = JSON.parse(sessionStorage.getItem("campusHubSession"));
const token = session?.accessToken;

let questions = [];
let currentIndex = 0;
let answers = {};
let timeLeft = 0;
let timer;
let isSubmitted = false;

const questionText = document.querySelector(".question-text");
const optionsList = document.querySelector(".options-list");
const quizTitle = document.querySelector(".add_button p");
const counter = document.querySelector(".q-count");
const timerBox = document.querySelector(".quiz-timer");

document.addEventListener("DOMContentLoaded", async () => {
    console.log("QUIZ JS LOADED");

    if (!quizId || !subject || !token) {
        console.error("Missing quiz data or token");
        return;
    }

    try {
        const res = await fetch(
            `https://campus-hup-api--ahmedarafa20044.replit.app/api/v1/${subject}/quiz/${quizId}/`,
            {
                headers: { Authorization: `Bearer ${token}` }
            }
        );

        if (!res.ok) throw new Error("Failed to load quiz");

        const data = await res.json();
        console.log("quiz data:", data);

        questions = data.questions || [];

        if (!questions.length) {
            questionText.innerText = "No questions found";
            return;
        }

        quizTitle.innerText = data.title;

        timeLeft = (data.duration_minutes || 0) * 60;

        sessionStorage.setItem(`quiz_${quizId}_start`, Date.now());

        startTimer();
        renderQuestion();
        setupButtons();

    } catch (err) {
        console.error(err);
    }
});


function startTimer() {
    timer = setInterval(() => {
        if (timeLeft <= 0) {
            clearInterval(timer);
            alert("Time finished!");
            submitQuiz();
            return;
        }

        timeLeft--;

        const m = Math.floor(timeLeft / 60);
        const s = timeLeft % 60;

        if (timerBox) {
            timerBox.innerText = `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
        }
    }, 1000);
}


function renderQuestion() {
    const q = questions[currentIndex];
    if (!q) return;

    questionText.innerText = q.text;

    const options = [
        { key: 1, value: q.choice_1 },
        { key: 2, value: q.choice_2 },
        { key: 3, value: q.choice_3 },
        { key: 4, value: q.choice_4 }
    ];

    optionsList.innerHTML = "";

    options.forEach(opt => {
        if (!opt.value) return;

        const div = document.createElement("div");
        div.className = "option";
        div.innerText = opt.value;

        if (answers[q.id] === opt.key) {
            div.classList.add("active");
        }

        div.onclick = () => {
            document.querySelectorAll(".option")
                .forEach(o => o.classList.remove("active"));

            div.classList.add("active");
            answers[q.id] = opt.key;
        };

        optionsList.appendChild(div);
    });

    if (counter) {
        counter.innerText = `Question: ${currentIndex + 1}/${questions.length}`;
    }
}


function setupButtons() {
    const nextBtn = document.querySelector(".next");
    const prevBtn = document.querySelector(".prev");
    const submitBtn = document.querySelector("#submitQuizBtn");

    if (nextBtn) {
        nextBtn.onclick = () => {
            if (currentIndex < questions.length - 1) {
                currentIndex++;
                renderQuestion();
            }
        };
    }

    if (prevBtn) {
        prevBtn.onclick = () => {
            if (currentIndex > 0) {
                currentIndex--;
                renderQuestion();
            }
        };
    }

    if (submitBtn) {
        submitBtn.onclick = submitQuiz;
    }
}


async function submitQuiz() {
    if (isSubmitted) return;

    clearInterval(timer);

    if (timeLeft <= 0) {
        alert("Time is already finished. Submission blocked.");
        return;
    }

    const payload = {
        answers: Object.keys(answers).map(qid => ({
            question_id: Number(qid),
            selected_choice: answers[qid]
        }))
    };

    console.log("SUBMIT PAYLOAD:", payload);

    try {
        const res = await fetch(
            `https://campus-hup-api--ahmedarafa20044.replit.app/api/v1/${subject}/quiz/${quizId}/submit/`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    Authorization: `Bearer ${token}`
                },
                body: JSON.stringify(payload)
            }
        );

        const data = await res.json();
        console.log("SUBMIT RESPONSE:", data);

        if (!res.ok) {
            alert(data.detail || "Submit failed");
            return;
        }

        isSubmitted = true;
        showSubmitted();

    } catch (err) {
        console.error(err);
        alert("Error submitting quiz");
    }
}


function showSubmitted() {
    document.getElementById("quizPage").style.display = "none";
    document.getElementById("resultPage").style.display = "flex";

    const scoreBox = document.querySelector(".score-number");
    if (scoreBox) {
        scoreBox.innerText = "Submitted ✔";
    }
}