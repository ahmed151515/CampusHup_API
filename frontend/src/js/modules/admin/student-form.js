document.addEventListener('DOMContentLoaded', () => {
    const firstNameInput = document.querySelector('input[name="firstName"]');
    const subjectNameInput = document.getElementById('subjectName');

    if (!firstNameInput || subjectNameInput) return;

    const saveBtn = document.getElementById('saveBtn') || document.getElementById('btnSave');
    const cancelBtn = document.getElementById('cancelBtn') || document.getElementById('btnCancel');
    const resetBtn = document.getElementById('resetBtn') || document.getElementById('btnReset');
    const form = document.getElementById('studentForm') || document.querySelector('form');

    cancelBtn?.addEventListener('click', () => {
        window.location.href = 'students-list.html';
    });

    resetBtn?.addEventListener('click', () => {
        if (form) form.reset();
    });

    saveBtn?.addEventListener('click', (e) => {
        e.preventDefault();

        const payload = {};
        if (form) {
            new FormData(form).forEach((value, key) => {
                payload[key] = value;
            });
        } else {
            document.querySelectorAll('input[name], select[name], textarea[name]').forEach(field => {
                payload[field.name] = field.value;
            });
        }

        if (!payload.firstName) {
            alert('Please enter name!');
            return;
        }

        let studentsList = window.CampusHub
            ? CampusHub.getStorage('allStudents', [])
            : JSON.parse(localStorage.getItem('allStudents') || '[]');
        studentsList.push(payload);
        if (window.CampusHub) CampusHub.setStorage('allStudents', studentsList);
        else localStorage.setItem('allStudents', JSON.stringify(studentsList));

        alert('Student Added!');
        window.location.href = 'students-list.html';
    });
});
