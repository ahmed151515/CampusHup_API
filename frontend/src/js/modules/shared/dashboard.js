document.addEventListener("DOMContentLoaded", async () => {

    const API = "https://campus-hup-api--ahmedarafa20044.replit.app";

    const getSession = () =>
        JSON.parse(
            sessionStorage.getItem("campusHubSession") ||
            localStorage.getItem("campusHubSession")
        );

    const session = getSession();

    if (!session) {
        console.error("No session found");
        return;
    }

    const subjectsGrid = document.getElementById("subjectsGrid");
    const subjectsCountEl = document.querySelector(".subjects-count");

    if (!subjectsGrid) return;

    async function getCourses() {

        try {

            const res = await fetch(`${API}/api/v1/courses/`, {
                headers: {
                    Authorization: `Bearer ${session.accessToken}`
                }
            });

            if (!res.ok) {
                throw new Error("Failed to load courses");
            }

            const data = await res.json();

            console.log(" COURSES =", data);

            return Array.isArray(data) ? data : [];

        } catch (err) {

            console.error("Courses Error:", err);

            return [];
        }
    }

    function renderSubjects(courses) {

        subjectsGrid.innerHTML = "";

        if (!courses.length) {

            subjectsGrid.innerHTML = `
                <div style="
                    padding:20px;
                    text-align:center;
                    color:#888;
                    width:100%;
                ">
                    No subjects assigned yet
                </div>
            `;

            return;
        }

        courses.forEach((course, index) => {

            const colorClass = index % 2 === 0 ? "blue" : "green";

            const card = document.createElement("div");

            card.className = `sub-card ${colorClass}`;

           card.innerHTML = `
    <div class="sub-header">
        ${course.course_name || course.course_code}
    </div>

    <div class="sub-footer" style="
        display:grid;
        grid-template-columns:repeat(4,1fr);
        gap:8px;
       
        text-align:center;
    ">
        <div data-type="book">Books</div>
        <div data-type="sheet">Sheets</div>
        <div data-type="quiz">Quizzes</div>
        <div data-type="attendance">Attendance</div>
    </div>
`;

            card.querySelectorAll(".sub-footer > div").forEach(btn => {

                btn.style.cursor = "pointer";

                btn.addEventListener("click", (e) => {

                    e.stopPropagation();

                    const type = btn.dataset.type;

                    const subject =
                        course.course_name || course.course_code;

                    const encodedSubject =
                        encodeURIComponent(subject);

                    if (type === "book") {

                         window.location.href =
        `book-list.html?subject=${course.course_code}`;
                    }

                    if (type === "sheet") {

                        window.location.href =
                            `sheet-list.html?subject=${course.course_code}`;
                    }

                    if (type === "quiz") {

                        window.location.href =
                            `quizzes-list.html?subject=${course.course_code}`;
                    }
                    if (type === "attendance") {

                        window.location.href =
                            `attendance.html?subject=${course.course_code}`;
                    }
                });
            });

            subjectsGrid.appendChild(card);
        });
    }

    const courses = await getCourses();

    renderSubjects(courses);

    console.log(" SUBJECTS COUNT =", courses.length);

    if (subjectsCountEl) {
        subjectsCountEl.textContent = courses.length;
    }

});