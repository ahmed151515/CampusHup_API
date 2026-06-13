document.addEventListener("DOMContentLoaded", async () => {

    const tbody = document.querySelector(".students-table tbody");
    const thead = document.querySelector(".students-table thead");

    const params = new URLSearchParams(window.location.search);

    const courseCode = params.get("subject");
    const quizId = params.get("id");

    console.log("COURSE:", courseCode);
    console.log("QUIZ ID:", quizId);

    const session = JSON.parse(
        sessionStorage.getItem("campusHubSession") || "{}"
    );

    const token = session.accessToken;

    thead.innerHTML = `
        <tr>
            <th>No.</th>
            <th>Student</th>
            <th>Score</th>
            <th>Submitted At</th>
        </tr>
    `;

    if (!courseCode || !quizId) {
        tbody.innerHTML = `
            <tr>
                <td colspan="4" style="text-align:center;color:red;">
                    Missing course code or quiz id
                </td>
            </tr>
        `;
        return;
    }

    try {

        const res = await fetch(
            `https://campus-hup-api--ahmedarafa20044.replit.app/api/v1/${courseCode}/quiz/${quizId}/submissions/`,
            {
                method: "GET",
                headers: {
                    "Content-Type": "application/json",
                    Authorization: `Bearer ${token}`
                }
            }
        );

        const data = await res.json();

        console.log("SUBMISSIONS RESPONSE:", data);

        if (!res.ok) {
            throw new Error(`API Error: ${res.status}`);
        }

        const submissions = Array.isArray(data)
            ? data
            : data.submissions || [];

        if (submissions.length === 0) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="4" style="text-align:center;">
                        No submissions found
                    </td>
                </tr>
            `;
            return;
        }

        tbody.innerHTML = submissions.map((submission, index) => {

            const studentName =
                submission.student_name ||
                submission.student ||
                submission.user ||
                "-";

            const score =
                submission.score ??
                submission.total_score ??
                "-";

            const submittedAt =
                submission.submitted_at ||
                submission.created_at ||
                "-";

            return `
                <tr>
                    <td>${String(index + 1).padStart(2, "0")}</td>
                    <td>${studentName}</td>
                    <td>${score}</td>
                    <td>${submittedAt}</td>
                </tr>
            `;
        }).join("");

    } catch (error) {

        console.error("SUBMISSIONS ERROR:", error);

        tbody.innerHTML = `
            <tr>
                <td colspan="4" style="text-align:center;color:red;">
                    Failed to load submissions
                </td>
            </tr>
        `;
    }

});