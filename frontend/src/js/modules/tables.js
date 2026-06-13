document.addEventListener('DOMContentLoaded', () => {
    const page = CampusUtils.getCurrentPageName(); 
    const cardBg = document.querySelector('.cardBg');
    if (!cardBg) return;

    const table = cardBg.querySelector('table');
    if (table) {
        CampusUtils.initTableSearch(cardBg);
        CampusUtils.initPagination(cardBg);
        CampusUtils.initDeleteActions(cardBg);
    }

    cardBg.querySelectorAll('img[src*="Group 30060"]').forEach((icon) => {
        icon.style.cursor = 'pointer';
        icon.addEventListener('click', (event) => {
            event.stopPropagation();
            const row = icon.closest('tr');
            const id = row.dataset.id || '';
            const role = CampusUtils.getRoleFromPath();

            if (page === 'quizzes-list.html' && role === 'instructor') {
                window.location.href = id ? `quiz-per-subject.html?quizId=${encodeURIComponent(id)}` : 'quiz-per-subject.html';
            } else if (page === 'sheets-list.html' && role === 'instructor') {
                window.location.href = id ? `upload-sheet.html?sheetId=${encodeURIComponent(id)}` : 'upload-sheet.html';
            } else {
                window.location.href = 'quiz.html';
            }
        });
    });

    if (page === 'quizzes-list.html' && CampusUtils.getRoleFromPath() === 'instructor') {
        const addQuizLink = document.querySelector('footer a');
        if (addQuizLink) {
            const params = new URLSearchParams(window.location.search);
            const subject = params.get('subject');
            addQuizLink.setAttribute('href', `quiz-per-subject.html?subject=${encodeURIComponent(subject)}`);
        }
    }
});