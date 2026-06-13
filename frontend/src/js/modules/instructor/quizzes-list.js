document.addEventListener("DOMContentLoaded", () => {

    const tbody = document.querySelector("table tbody");

    const session = CampusAuth.getSession();
    const params = new URLSearchParams(window.location.search);
    const courseCode = params.get("subject");

    if (!session || session.role !== "lecturer") {
        tbody.innerHTML = `<tr><td colspan="6">Unauthorized</td></tr>`;
        return;
    }

    if (!courseCode) {
        tbody.innerHTML = `<tr><td colspan="6">Course code missing</td></tr>`;
        return;
    }

    async function loadQuizzes() {
        try {
            const res = await CampusAuth.authorizedFetch(
                `/api/v1/${courseCode}/quiz/`
            );

            const data = await res.json();

            if (!res.ok) throw new Error("Failed to load quizzes");

            renderTable(data);

        } catch (err) {
            console.error(err);
            tbody.innerHTML = `<tr><td colspan="6">Error loading quizzes</td></tr>`;
        }
    }

    function renderTable(quizzes) {

        if (!quizzes || quizzes.length === 0) {
            tbody.innerHTML = `<tr><td colspan="6">No quizzes found</td></tr>`;
            return;
        }

        tbody.innerHTML = quizzes.map((q, index) => `
            <tr>
                <td>${index + 1}</td>
                <td>${q.title || "-"}</td>
                <td>${q.question_count ?? (q.questions?.length || 0)}</td>
                <td>${q.description || "-"}</td>
                <td>${q.duration_minutes || "-"} min</td>
                <td>
                   
                    <button onclick="editQuiz(${q.id})">Edit</button>
                    <button onclick="deleteQuiz(${q.id})">Delete</button>
                    <button onclick="viewSubmissions(${q.id})">Submissions</button>
                </td>
            </tr>
        `).join("");
    }


    window.editQuiz = function (id) {
        window.location.href =
            `quiz-per-subject.html?id=${id}&subject=${courseCode}&mode=edit`;
    };


    window.deleteQuiz = async function (id) {

        if (!confirm("Delete this quiz?")) return;

        try {
            const res = await CampusAuth.authorizedFetch(
                `/api/v1/${courseCode}/quiz/${id}/`,
                { method: "DELETE" }
            );

            if (res.status === 204) {
                alert("Deleted successfully");
                loadQuizzes();
            } else {
                alert("Delete failed");
            }

        } catch (err) {
            console.error(err);
            alert("Error deleting quiz");
        }
    };

    window.viewSubmissions = function (id) {
        window.location.href =
            `quiz-submissions.html?id=${id}&subject=${courseCode}`;
    };

    loadQuizzes();
});