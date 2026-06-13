document.addEventListener('DOMContentLoaded', async () => {

    const API = "https://campus-hup-api--ahmedarafa20044.replit.app";

    const tableBody = document.querySelector('.students-table tbody');

    const session = JSON.parse(
        sessionStorage.getItem('campusHubSession') ||
        localStorage.getItem('campusHubSession') ||
        "{}"
    );

    if (!session?.accessToken) return;

    const addBtn = document.getElementById("addBtn");

    addBtn?.addEventListener("click", () => {
        window.location.href = "add-student.html?mode=create";
    });


    const assignModal = document.getElementById('assignModal');
    const courseSelect = document.getElementById('courseSelect');
    const btnAssignSave = document.getElementById('btnAssignSave');
    const btnAssignCancel = document.getElementById('btnAssignCancel');

    let selectedStudentId = null;

    async function fetchStudents() {

        try {
            const res = await fetch(`${API}/api/v1/accounts/students/`, {
                headers: {
                    Authorization: `Bearer ${session.accessToken}`
                }
            });

            const data = await res.json();
            render(Array.isArray(data) ? data : (data.results || []));

        } catch (err) {
            console.error(err);
            CampusHub.showToast("Failed to load students", "error");
        }
    }

    function render(students) {

        tableBody.innerHTML = "";

        students.forEach((s, i) => {

            tableBody.innerHTML += `
                <tr>
                    <td>${i + 1}</td>
                    <td>${s.first_name || ""} ${s.last_name || ""}</td>
                    <td>${s.college_id}</td>
                    <td>${s.department || "-"}</td>
                    <td>${s.email || "-"}</td>
                    <td>
                        <button class="assign-btn" data-id="${s.college_id}">Assign</button>
                        <button class="edit-btn" data-id="${s.college_id}">Edit</button>
                        <button class="delete-btn" data-id="${s.college_id}">Delete</button>
                    </td>
                </tr>
            `;
        });
    }

    function editStudent(id) {
        window.location.href = `add-student.html?mode=edit&id=${id}`;
    }

    async function deleteStudent(id) {

        if (!confirm("Delete this student?")) return;

        try {

            const res = await fetch(`${API}/api/v1/accounts/students/${id}/`, {
                method: "DELETE",
                headers: {
                    Authorization: `Bearer ${session.accessToken}`
                }
            });

            if (res.status === 204) {
                CampusHub.showToast("Student deleted", "success");
                fetchStudents();
            } else {
                CampusHub.showToast("Delete failed", "error");
            }

        } catch (err) {
            console.error(err);
            CampusHub.showToast("Server error", "error");
        }
    }

    document.addEventListener("click", async (e) => {

        const assignBtn = e.target.closest(".assign-btn");
        const editBtn = e.target.closest(".edit-btn");
        const deleteBtn = e.target.closest(".delete-btn");

        if (editBtn) {
            editStudent(editBtn.dataset.id);
        }

        if (deleteBtn) {
            deleteStudent(deleteBtn.dataset.id);
        }

        if (assignBtn) {

            selectedStudentId = assignBtn.dataset.id;

            try {
                const res = await fetch(`${API}/api/v1/courses/`, {
                    headers: {
                        Authorization: `Bearer ${session.accessToken}`
                    }
                });

                const data = await res.json();
                const courses = Array.isArray(data) ? data : (data.results || []);

                courseSelect.innerHTML = courses.map(c => `
                    <option value="${c.course_code}">
                        ${c.name || c.course_code}
                    </option>
                `).join('');

                assignModal.style.display = "flex";

            } catch (err) {
                console.error(err);
                CampusHub.showToast("Failed to load courses", "error");
            }
        }
    });

    btnAssignSave?.addEventListener('click', async () => {

        const courseCode = courseSelect.value;

        try {

            const res = await fetch(
                `${API}/api/v1/courses/${courseCode}/enroll/`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        Authorization: `Bearer ${session.accessToken}`
                    },
                    body: JSON.stringify({
                        student: selectedStudentId,
                        status: "active",
                        grade: ""
                    })
                }
            );

            if (res.ok) {
                CampusHub.showToast("Assigned successfully", "success");
                assignModal.style.display = "none";
                fetchStudents();
            } else {
                CampusHub.showToast("Assign failed", "error");
            }

        } catch (err) {
            console.error(err);
            CampusHub.showToast("Server error", "error");
        }
    });

    btnAssignCancel?.addEventListener('click', () => {
        assignModal.style.display = "none";
        selectedStudentId = null;
    });

    fetchStudents();

});