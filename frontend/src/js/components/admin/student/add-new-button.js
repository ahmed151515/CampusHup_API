document.addEventListener('DOMContentLoaded', async () => {
    const tableBody = document.querySelector('.students-table tbody');
    const searchInput = document.getElementById("inputSearch");
    const addBtn = document.getElementById("addBtn");

    async function fetchStudents() {
        try {
            const response = await CampusAuth.authorizedFetch('/api/v1/accounts/students/');
            if (!response.ok) throw new Error('Failed to fetch');
            const data = await response.json();
            renderStudents(data);
        } catch (error) {
            console.error(error);
        }
    }

    function renderStudents(students) {
    tableBody.innerHTML = '';
    students.forEach((student, index) => {
        const row = document.createElement('tr');
       // استبدلي هذا الجزء تماماً داخل الـ forEach
row.innerHTML = `
    <td>${index + 1}</td>
    <td>${student.first_name} ${student.last_name}</td>
    <td>${student.college_id}</td>
    <td>${student.email}</td>
    <td>
        <div class="action-icons d-flex gap-2">
            <img src="../../assets/images/editIcon.svg" style="width:20px; height:20px; cursor:pointer;" onclick="editStudent('${student.college_id}')">
            <img src="../../assets/images/delete_icon_184061 1.svg" style="width:20px; height:20px; cursor:pointer;" onclick="confirmDelete('${student.college_id}')">
        </div>
    </td>
`;
        tableBody.appendChild(row);
    });
}

    if (addBtn) {
        addBtn.addEventListener('click', () => {
            window.location.href = 'add-student.html';
        });
    }

    searchInput.addEventListener("input", function () {
        const filter = this.value.toLowerCase().trim();
        const rows = tableBody.querySelectorAll("tr");
        rows.forEach(row => {
            row.style.display = row.textContent.toLowerCase().includes(filter) ? "" : "none";
        });
    });

    fetchStudents();
});

window.editStudent = function(studentId) {
    sessionStorage.setItem('editStudentId', studentId);
   window.location.href = `add-student.html?id=${collegeId}`;
};

window.confirmDelete = function(studentId) {
    if (typeof CampusHub !== 'undefined') {
        CampusHub.showConfirm('Are you sure you want to delete this student?', () => {
            deleteStudent(studentId);
        });
    }
};

async function deleteStudent(studentId) {
    try {
        const response = await CampusAuth.authorizedFetch(`/api/v1/accounts/students/${studentId}/`, {
            method: 'DELETE'
        });
        if (response.ok) {
            CampusHub.showToast('Student deleted successfully', 'success');
            location.reload();
        } else {
            throw new Error('Delete failed');
        }
    } catch (error) {
        console.error(error);
        CampusHub.showToast('Failed to delete student', 'error');
    }
}