document.addEventListener('DOMContentLoaded', async () => {
    const treeBody = document.querySelector('.tree-body');
    if (!treeBody) return;

    if (window.loadCampusServices) {
        try {
            await window.loadCampusServices();
        } catch (e) {
            console.warn('Services load skipped', e);
        }
    }

    const student = window.StudentAccess?.requireStudent?.();
    if (!student) return;

    const courses = StudentAccess.getRegisteredCourses(student);
    if (!courses.length) {
        treeBody.innerHTML = '<div class="flex-fill px-3 py-4"><p style="color:#666;padding:24px;">No registered courses. Contact your administrator to enroll in subjects.</p></div>';
        return;
    }

    const books = ContentCatalog.getBooksForStudent(student);
    const sheets = ContentCatalog.getSheetsForStudent(student);
    const quizzes = ContentCatalog.getQuizzesForStudent(student);

    function escapeHtml(value) {
        return String(value)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;');
    }

    function itemsForCourse(items, course) {
        const key = String(course).trim().toLowerCase();
        return items.filter(item => StudentAccess.getCourseId(item).toLowerCase() === key);
    }

    treeBody.innerHTML = '';

    courses.forEach((course, index) => {
        const col = document.createElement('div');
        col.className = 'flex-fill px-3 py-4 position-relative';

        const courseBooks = itemsForCourse(books, course);
        const courseSheets = itemsForCourse(sheets, course);
        const courseQuizzes = itemsForCourse(quizzes, course);

        const colors = ['bule-card', 'green-card', 'purple-card', 'pink-card', 'orang-card'];
        const colorClass = colors[index % colors.length];

        col.innerHTML = `
            <div class="course-card ${colorClass} p-3 rounded-3 mb-4 shadow-sm mx-auto">
                <span class="course-code fw-bold text-uppercase">${escapeHtml(course)}</span>
                <h5 class="text-capitalize fw-bold">Course Materials</h5>
            </div>
            <div class="course-card p-3 rounded-3 mb-3 shadow-sm mx-auto" style="background:#f8f9fa;">
                <p class="fw-bold mb-2">Books (${courseBooks.length})</p>
                ${courseBooks.length
                    ? courseBooks.map(b => `<a href="book.html?bookId=${encodeURIComponent(b.id)}" style="display:block;font-size:13px;margin-bottom:4px;">${escapeHtml(b.title || 'Untitled')}</a>`).join('')
                    : '<span style="font-size:13px;color:#888;">None</span>'}
            </div>
            <div class="course-card p-3 rounded-3 mb-3 shadow-sm mx-auto" style="background:#f8f9fa;">
                <p class="fw-bold mb-2">Sheets (${courseSheets.length})</p>
                ${courseSheets.length
                    ? courseSheets.map(s => `<a href="sheets.html?sheetId=${encodeURIComponent(s.id)}" style="display:block;font-size:13px;margin-bottom:4px;">${escapeHtml(s.title || 'Untitled')}</a>`).join('')
                    : '<span style="font-size:13px;color:#888;">None</span>'}
            </div>
            <div class="course-card p-3 rounded-3 mb-3 shadow-sm mx-auto" style="background:#f8f9fa;">
                <p class="fw-bold mb-2">Quizzes (${courseQuizzes.length})</p>
                ${courseQuizzes.length
                    ? courseQuizzes.map(q => `<a href="quiz.html?quizId=${encodeURIComponent(q.id)}" style="display:block;font-size:13px;margin-bottom:4px;">${escapeHtml(q.title || 'Quiz')}</a>`).join('')
                    : '<span style="font-size:13px;color:#888;">None</span>'}
            </div>
            <div class="course-card p-3 rounded-3 mb-3 shadow-sm mx-auto" style="background:#f8f9fa;">
                <p class="fw-bold mb-2">Assignments</p>
                <span style="font-size:13px;color:#888;">View sheets marked as assignments</span>
            </div>`;

        treeBody.appendChild(col);
    });
});
