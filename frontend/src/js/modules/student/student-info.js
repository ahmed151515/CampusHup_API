document.addEventListener('DOMContentLoaded', () => {
    const profile = JSON.parse(localStorage.getItem('currentStudentProfile') || 'null');
    const students = JSON.parse(localStorage.getItem('allStudents') || '[]');
    const source = profile || students[0];

    if (source) {
        const nameEl = document.querySelector('.InstructorInfo .name, .nav .name');
        if (nameEl && source.firstName) {
            nameEl.textContent = `${source.firstName} ${source.lastName || ''}`.trim();
        }
        localStorage.setItem('currentStudentProfile', JSON.stringify(source));
    }

    document.querySelector('.topBar .option')?.addEventListener('click', () => {
        alert('Notifications panel (demo).');
    });
});
