document.addEventListener('DOMContentLoaded', async () => {

    const tableBody = document.querySelector('.students-table tbody');
    const btnAddInstructor = document.getElementById('btnAddInstructor');

    if (!tableBody) return;

    const API = 'https://campus-hup-api--ahmedarafa20044.replit.app';

    const getSession = () =>
        JSON.parse(
            sessionStorage.getItem('campusHubSession') ||
            localStorage.getItem('campusHubSession')
        );

    let instructors = [];
    let courses = [];

    // ================= LOAD COURSES =================
    const loadCourses = async () => {
        const session = getSession();
        if (!session) return;

        try {
            const res = await fetch(`${API}/api/v1/courses/`, {
                headers: {
                    Authorization: `Bearer ${session.accessToken}`
                }
            });

            if (!res.ok) throw new Error("Failed to load courses");

            courses = await res.json();
            console.log("COURSES LOADED =>", courses);

        } catch (err) {
            console.error(err);
            showToast("Failed to load courses", "error");
        }
    };

    // ================= LOAD INSTRUCTORS =================
    const loadInstructors = async () => {
        const session = getSession();
        if (!session) return;

        try {
            const res = await fetch(`${API}/api/v1/accounts/faculty/`, {
                headers: {
                    Authorization: `Bearer ${session.accessToken}`
                }
            });

            if (!res.ok) throw new Error("Failed to load instructors");

            instructors = await res.json();
            renderTable(instructors);

        } catch (err) {
            console.error(err);
            showToast("Failed to load instructors", "error");
        }
    };

    // ================= RENDER TABLE =================
    const renderTable = (list) => {
        tableBody.innerHTML = list.map((item, index) => `
            <tr data-id="${item.college_id}">
                <td>${(index + 1).toString().padStart(2, '0')}</td>

                <td>
                    <div class="student-info">
                        <img src="../../assets/images/studentPhoto.svg"
                             style="width:35px;height:35px;border-radius:50%;object-fit:cover;">
                        <p>${item.first_name || ''} ${item.last_name || ''}</p>
                    </div>
                </td>

                <td>${item.department || ''}</td>
                <td>${item.email || ''}</td>
                <td>${item.college_id || ''}</td>

                <td>
                    <div class="action-icons">
                        <img src="../../assets/images/assign.svg"
                             class="assign-btn"
                             style="cursor:pointer"
                             title="Assign Course">

                        <img src="../../assets/images/new.svg"
                             class="edit-btn"
                             style="cursor:pointer">

                        <img src="../../assets/images/delete_icon_184061 1.svg"
                             class="delete-btn"
                             style="cursor:pointer">
                    </div>
                </td>
            </tr>
        `).join('');
    };

    // ================= ASSIGN API =================
    const assignFaculty = async (courseCode, facultyId) => {
        const session = getSession();
        if (!session) return false;

        try {
            const res = await fetch(
                `${API}/api/v1/courses/${courseCode}/assign-faculty/`,
                {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        Authorization: `Bearer ${session.accessToken}`
                    },
                    body: JSON.stringify({
                        faculty: facultyId,
                        role: "lecturer"
                    })
                }
            );

            const data = await res.json().catch(() => ({}));

            console.log("API RESPONSE =>", data);

            if (!res.ok) {
                showToast(
                    data.detail || "Assignment failed",
                    "error"
                );
                return false;
            }

            return true;

        } catch (err) {
            console.error(err);
            showToast("Network error", "error");
            return false;
        }
    };

    // ================= MODAL =================
    const openAssignModal = async (facultyId) => {

        const session = getSession();

        if (!session) {
            showToast("No session found", "error");
            return;
        }

        // load courses if empty
        if (!courses || courses.length === 0) {
            try {
                const res = await fetch(`${API}/api/v1/courses/`, {
                    headers: {
                        Authorization: `Bearer ${session.accessToken}`
                    }
                });

                courses = await res.json();

            } catch (err) {
                console.error(err);
                showToast("Failed to load courses", "error");
                return;
            }
        }

        if (!courses.length) {
            showToast("No courses available", "error");
            return;
        }

        // modal
        const modal = document.createElement("div");
        modal.style.position = "fixed";
        modal.style.top = "0";
        modal.style.left = "0";
        modal.style.width = "100%";
        modal.style.height = "100%";
        modal.style.background = "rgba(0,0,0,0.6)";
        modal.style.display = "flex";
        modal.style.justifyContent = "center";
        modal.style.alignItems = "center";
        modal.style.zIndex = "9999";

        const options = courses.map(c => `
            <option value="${c.course_code}">
                ${c.course_code} - ${c.course_name}
            </option>
        `).join('');

        modal.innerHTML = `
            <div style="background:#fff;padding:20px;border-radius:10px;min-width:320px;">
                
                <h3>Assign Course</h3>

                <select id="courseSelect" style="width:100%;padding:8px;margin-top:10px;">
                    ${options}
                </select>

                <div style="margin-top:15px;display:flex;gap:10px;">
                    <button id="confirmAssign">Assign</button>
                    <button id="closeModal">Cancel</button>
                </div>

            </div>
        `;

        document.body.appendChild(modal);

        // close
        document.getElementById("closeModal").onclick = () => {
            modal.remove();
        };

        // confirm
        document.getElementById("confirmAssign").onclick = async () => {

            const courseCode = document.getElementById("courseSelect").value;

            // 🔥 FRONTEND CHECK (IMPORTANT FIX)
            const selectedCourse = courses.find(c => c.course_code === courseCode);

            if (selectedCourse?.lecturer) {
                showToast("This course already has a lecturer", "error");
                return;
            }

            console.log("ASSIGN =>", { courseCode, facultyId });

            const ok = await assignFaculty(courseCode, facultyId);

            if (ok) {
                showToast("Assigned successfully");
                modal.remove();

                // refresh courses state
                await loadCourses();
            }
        };
    };

    // ================= EVENTS =================
    tableBody.addEventListener('click', async (e) => {

        const row = e.target.closest('tr');
        if (!row) return;

        const facultyId = row.dataset.id;
        const session = getSession();

        if (e.target.classList.contains('delete-btn')) {

            if (!confirm("Are you sure?")) return;

            const res = await fetch(
                `${API}/api/v1/accounts/faculty/${facultyId}/`,
                {
                    method: 'DELETE',
                    headers: {
                        Authorization: `Bearer ${session.accessToken}`
                    }
                }
            );

            if (res.ok) {
                row.remove();
                showToast("Deleted successfully");
            }
        }

        if (e.target.classList.contains('edit-btn')) {
            window.location.href = `instructor-info.html?id=${facultyId}`;
        }

        if (e.target.classList.contains('assign-btn')) {
            openAssignModal(facultyId);
        }
    });

    btnAddInstructor?.addEventListener('click', () => {
        window.location.href = 'instructor-info.html';
    });

    // ================= INIT =================
    await loadCourses();
    await loadInstructors();
});