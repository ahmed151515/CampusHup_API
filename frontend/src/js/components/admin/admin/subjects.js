document.addEventListener("DOMContentLoaded", () => {
    loadCourses();

    const btnAdd = document.getElementById('btnAddCourse');
    if (btnAdd) {
        btnAdd.addEventListener('click', () => {
            sessionStorage.removeItem('editCourseCode');
            window.location.href = 'subject-info.html';
        });
    }
});

async function loadCourses() {
    const tableBody = document.getElementById('coursesTableBody');
    const session = JSON.parse(sessionStorage.getItem('campusHubSession') || localStorage.getItem('campusHubSession'));

    if (!session) return;

    try {
        const response = await fetch('https://campus-hup-api--ahmedarafa20044.replit.app/api/v1/courses/', {
            headers: { 'Authorization': `Bearer ${session.accessToken}` }
        });

        const courses = await response.json();
        
        tableBody.innerHTML = courses.map((course, index) => {
            return `
                <tr>
                    <td>${index + 1}</td>
                    <td>${course.course_name}</td>
                    <td>${course.course_code}</td>
                    <td>${course.department }</td> 
                    <td>${course.credit_hours}</td>
                    <td>
                        <div class="action-icons d-flex gap-2">
                            <img src="../../assets/images/editIcon.svg" style="cursor:pointer" onclick="editCourse('${course.course_code}')">
                            <img src="../../assets/images/delete_icon_184061 1.svg" style="cursor:pointer" onclick="confirmDelete('${course.course_code}')">
                        </div>
                    </td>
                </tr>
            `;
        }).join('');

        if (typeof window.refreshTable === 'function') {
            window.refreshTable();
        }
        
        if (typeof window.bindPaginationControls === 'function') {
            window.bindPaginationControls();
        }
        if (typeof window.bindLegacyPagination === 'function') {
            window.bindLegacyPagination();
        }

    } catch (err) {
        CampusHub.showToast('Failed to load courses', 'error');
    }
}

function editCourse(courseCode) {
    sessionStorage.setItem('editCourseCode', courseCode);
    window.location.href = 'subject-info.html';
}

function confirmDelete(courseCode) {
    CampusHub.showConfirm('Are you sure you want to delete this course?', () => {
        deleteCourse(courseCode);
    });
}

async function deleteCourse(courseCode) {
    const session = JSON.parse(sessionStorage.getItem('campusHubSession') || localStorage.getItem('campusHubSession'));
    
    const url = `https://campus-hup-api--ahmedarafa20044.replit.app/api/v1/courses/${encodeURIComponent(courseCode)}/`;

    try {
        const response = await fetch(url, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${session.accessToken}` }
        });
        
        if (response.ok || response.status === 204) {
            CampusHub.showToast('Course deleted successfully', 'success');
            loadCourses();
        } else {
            CampusHub.showToast('Failed to delete: ' + response.status, 'error');
        }
    } catch (err) {
        CampusHub.showToast('Connection error', 'error');
    }
}