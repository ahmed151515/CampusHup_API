console.log("quiz.js loaded");

window.addEventListener("DOMContentLoaded", () => {

    // ===== ELEMENTS =====
    const editor = document.getElementById("editor");
    const questionTitle = document.getElementById("question-title");

    const startDate = document.getElementById("quiz-start-date");
    const endDate = document.getElementById("quiz-end-date");
    const duration = document.getElementById("quiz-duration");
    const description = document.getElementById("quiz-description");

    const saveBtn = document.getElementById("btn-save");
    const resetBtn = document.getElementById("btn-reset");
    const cancelBtn = document.getElementById("btn-cancel");
    const addQuestionBtn = document.getElementById("add-question-btn");

    const choiceInputs = () =>
        document.querySelectorAll(".question-block input[type='text']");

    const marksInput = document.querySelector(".question-block input[type='number']");
    const correctSelect = document.querySelector(".question-block select");

    const session = JSON.parse(sessionStorage.getItem("campusHubSession") || "{}");
    const token = session.accessToken;

    const params = new URLSearchParams(window.location.search);
    const courseCode = params.get("subject") || "CS1212";
    const quizId = params.get("id");
    const mode = params.get("mode");

    let questions = [];
    let currentIndex = 0;

    function collectQuestion() {
        const inputs = choiceInputs();

        return {
            text: editor.innerText.trim(),
            order: currentIndex + 1,
            marks: Number(marksInput.value) || 1,
            choice_1: inputs[0]?.value || "",
            choice_2: inputs[1]?.value || "",
            choice_3: inputs[2]?.value || "",
            choice_4: inputs[3]?.value || "",
            correct_choice: Number(correctSelect.value) || 1
        };
    }

    function renderQuestion() {
        const q = questions[currentIndex];
        if (!q) return;

        questionTitle.innerText = `Question ${currentIndex + 1}`;

        editor.innerText = q.text || "";

        const inputs = choiceInputs();
        if (inputs.length === 4) {
            inputs[0].value = q.choice_1 || "";
            inputs[1].value = q.choice_2 || "";
            inputs[2].value = q.choice_3 || "";
            inputs[3].value = q.choice_4 || "";
        }

        if (marksInput) marksInput.value = q.marks || "";
        if (correctSelect) correctSelect.value = q.correct_choice || 1;
    }

    function init() {
        questions = [{
            text: "",
            choice_1: "",
            choice_2: "",
            choice_3: "",
            choice_4: "",
            marks: 1,
            correct_choice: 1,
            order: 1
        }];

        currentIndex = 0;
        renderQuestion();
    }

    async function loadQuizForEdit() {

        try {
            const res = await fetch(
                `https://campus-hup-api--ahmedarafa20044.replit.app/api/v1/${courseCode}/quiz/${quizId}/`,
                {
                    headers: {
                        Authorization: `Bearer ${token}`
                    }
                }
            );

            const data = await res.json();

            if (!res.ok) {
                console.error(data);
                init();
                return;
            }

            description.value = data.description || "";
            duration.value = data.duration_minutes || "";

            questions = data.questions || [];

            currentIndex = 0;
            renderQuestion();

        } catch (err) {
            console.error(err);
            init();
        }
    }

    if (mode === "edit" && quizId) {
        loadQuizForEdit();
    } else {
        init();
    }

    addQuestionBtn?.addEventListener("click", (e) => {
        e.preventDefault();

        questions[currentIndex] = collectQuestion();

        questions.push({
            text: "",
            choice_1: "",
            choice_2: "",
            choice_3: "",
            choice_4: "",
            marks: 1,
            correct_choice: 1,
            order: questions.length + 1
        });

        currentIndex = questions.length - 1;
        renderQuestion();
    });

    saveBtn?.addEventListener("click", async (e) => {
        e.preventDefault();

        questions[currentIndex] = collectQuestion();

        const payload = {
            title: description.value || "Quiz",
            description: description.value || "",
            duration_minutes: Number(duration.value) || 30,
            questions: questions
        };

        const url = mode === "edit"
            ? `https://campus-hup-api--ahmedarafa20044.replit.app/api/v1/${courseCode}/quiz/${quizId}/`
            : `https://campus-hup-api--ahmedarafa20044.replit.app/api/v1/${courseCode}/quiz/`;

        const method = mode === "edit" ? "PATCH" : "POST";

        try {
            const res = await fetch(url, {
                method,
                headers: {
                    "Content-Type": "application/json",
                    Authorization: `Bearer ${token}`
                },
                body: JSON.stringify(payload)
            });

            const data = await res.json();

            if (!res.ok) {
                console.error(data);
                throw new Error("Save failed");
            }

            alert("Quiz saved successfully");
            window.location.href = `quizzes-list.html?subject=${courseCode}`;

        } catch (err) {
            console.error(err);
        }
    });

    resetBtn?.addEventListener("click", () => {
        if (!confirm("Reset quiz?")) return;

        init();

        editor.innerText = "";
        document.querySelectorAll(".question-block input").forEach(i => i.value = "");
        if (correctSelect) correctSelect.value = 1;
        if (marksInput) marksInput.value = "";
    });

    cancelBtn?.addEventListener("click", () => {
        window.history.back();
    });

});