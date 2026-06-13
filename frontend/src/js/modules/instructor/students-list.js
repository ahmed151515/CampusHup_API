document.addEventListener("DOMContentLoaded", async () => {

    const tableBody = document.querySelector(".students-table tbody");

    const API = "https://campus-hup-api--ahmedarafa20044.replit.app";

    const session = JSON.parse(
        sessionStorage.getItem("campusHubSession") ||
        localStorage.getItem("campusHubSession")
    );

    if (!session?.accessToken) return;

    let courses = [];
    let enrolledStudents = [];

    async function loadCourses() {

        const res = await fetch(`${API}/api/v1/courses/`, {
            headers: {
                Authorization: `Bearer ${session.accessToken}`
            }
        });

        const data = await res.json();
        courses = Array.isArray(data) ? data : (data.results || []);
    }

    async function loadEnrollmentsFromCourses() {

        const results = await Promise.all(
            courses.map(async (course) => {

                try {

                    const res = await fetch(
                        `${API}/api/v1/courses/${course.course_code}/enrollments/`,
                        {
                            headers: {
                                Authorization: `Bearer ${session.accessToken}`
                            }
                        }
                    );

                    if (!res.ok) return [];

                    return await res.json();

                } catch {
                    return [];
                }
            })
        );

        enrolledStudents = results.flat();
    }

    function groupStudents() {

        const map = new Map();

        enrolledStudents.forEach(enroll => {

            const id = enroll.student;

            if (!map.has(id)) {

                map.set(id, {
                    id,
                    name: enroll.student_name,
                    courses: [enroll.course]
                });

            } else {

                map.get(id).courses.push(enroll.course);
            }
        });

        return Array.from(map.values());
    }

    function render() {

        const students = groupStudents();

        tableBody.innerHTML = "";

        if (!students.length) {

            tableBody.innerHTML = `
                <tr>
                    <td colspan="5" style="text-align:center;">
                        No students found OR no permission to fetch enrollments
                    </td>
                </tr>
            `;
            return;
        }

        students.forEach((s, i) => {

            tableBody.innerHTML += `
                <tr>
                    <td>${i + 1}</td>

                    <td>
                        <div class="student-info">
                            <img src="../../assets/images/studentPhoto.svg">
                            <p>${s.name}</p>
                        </div>
                    </td>

                    <td>${s.id}</td>

                    <td>${s.courses.join(", ")}</td>

                    <td>
                        <span style="color:green;">Active</span>
                    </td>
                </tr>
            `;
        });
    }

    await loadCourses();
    await loadEnrollmentsFromCourses();
    render();

});