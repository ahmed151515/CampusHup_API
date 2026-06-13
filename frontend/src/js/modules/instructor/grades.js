const FINAL_GRADES_KEY = 'instructorFinalGrades';

document.addEventListener('DOMContentLoaded', async () => {
    if (window.loadCampusServices) {
        try {
            await window.loadCampusServices();
        } catch (e) {
            console.warn('Services load skipped', e);
        }
    }

    const loadNav = () => {
        if (typeof window.initCampusHubInstructorNavigation === 'function') {
            window.initCampusHubInstructorNavigation();
            return;
        }
        const script = document.createElement('script');
        script.src = '../../js/utils/navigation.js';
        script.dataset.campusNav = 'true';
        script.onload = () => window.initCampusHubInstructorNavigation?.();
        document.head.appendChild(script);
    };

    loadNav();

    const params = new URLSearchParams(window.location.search);
    const quizIdFilter = params.get('quizId');
    const sheetIdFilter = params.get('sheetId');

    function escapeHtml(value) {
        return String(value)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;');
    }

    function formatDate(value) {
        if (!value) return '—';
        const d = new Date(value);
        if (Number.isNaN(d.getTime())) return String(value);
        return d.toLocaleDateString();
    }

    function getAllQuizzes() {
        const quizzes = window.ContentCatalog ? ContentCatalog.getQuizzes() : [];
        if (quizzes.length) return quizzes;
        try {
            return JSON.parse(localStorage.getItem('campusHub_quizzes') || '[]');
        } catch {
            return [];
        }
    }

    function renderQuizAttempts() {
        const quizCard = document.querySelectorAll('.card')[0];
        const tbody = quizCard?.querySelector('tbody');
        if (!tbody) return;

        let attempts = window.SubmissionsService
            ? SubmissionsService.getQuizAttempts()
            : JSON.parse(localStorage.getItem('quizAttempts') || '[]');

        if (quizIdFilter) {
            attempts = attempts.filter(a => a.quizId === quizIdFilter);
        }

        const quizzes = getAllQuizzes();
        const quizMap = new Map(quizzes.map(q => [q.id, q]));

        if (!attempts.length) {
            tbody.innerHTML = `<tr><td colspan="6" style="padding:20px;color:#666;">No quiz attempts recorded yet.</td></tr>`;
            return;
        }

        tbody.innerHTML = attempts.map(attempt => {
            const quiz = quizMap.get(attempt.quizId);
            const subject = quiz ? (quiz.subjectTitle || quiz.subject || '—') : '—';
            const title = quiz?.title || attempt.quizId || 'Quiz';
            const total = Array.isArray(attempt.answers) ? attempt.answers.length : 1;
            const scoreValue = typeof attempt.score === 'number' ? attempt.score : 0;
            const answersSummary = Array.isArray(attempt.answers)
                ? attempt.answers.map((a, i) => `Q${i + 1}: ${a.selectedIndex ?? '—'}`).join('; ')
                : '—';

            return `
                <tr title="${escapeHtml(answersSummary)}">
                    <td>${escapeHtml(title)}</td>
                    <td>${escapeHtml(subject)}</td>
                    <td>${escapeHtml(formatDate(attempt.timestamp))}</td>
                    <td>${escapeHtml(attempt.studentName || '—')}</td>
                    <td>${escapeHtml(attempt.studentId || '—')}</td>
                    <td><span class="grade-pill">${scoreValue}% (${total} Q)</span></td>
                </tr>`;
        }).join('');
    }

    function renderSheetSubmissions() {
        const assignmentCard = document.querySelectorAll('.card')[1];
        const tbody = assignmentCard?.querySelector('tbody');
        if (!tbody) return;

        let submissions = window.SubmissionsService
            ? SubmissionsService.getSheetSubmissions()
            : JSON.parse(localStorage.getItem('sheetSubmissions') || '[]');

        if (sheetIdFilter) {
            submissions = submissions.filter(s => s.sheetId === sheetIdFilter);
        }

        const sheets = window.InstructorSheetsState
            ? InstructorSheetsState.getSheets()
            : JSON.parse(localStorage.getItem('instructorSheets') || '[]');
        const sheetMap = new Map(sheets.map(s => [s.id, s]));

        if (!submissions.length) {
            tbody.innerHTML = `<tr><td colspan="6" style="padding:20px;color:#666;">No sheet submissions recorded yet.</td></tr>`;
            return;
        }

        tbody.innerHTML = submissions.map(sub => {
            const sheet = sheetMap.get(sub.sheetId);
            const title = sheet?.title || sub.sheetId || 'Sheet';
            const subject = sheet ? (sheet.subject || sheet.subjectTitle || '—') : '—';
            const answerPreview = typeof sub.answers === 'string'
                ? sub.answers.replace(/<[^>]+>/g, '').slice(0, 80)
                : JSON.stringify(sub.answers).slice(0, 80);

            return `
                <tr>
                    <td>${escapeHtml(title)}</td>
                    <td>${escapeHtml(subject)}</td>
                    <td>${escapeHtml(formatDate(sub.timestamp))}</td>
                    <td><span class="status-pill status-submitted">Submitted</span></td>
                    <td title="${escapeHtml(answerPreview)}">📄</td>
                    <td>${escapeHtml(sub.studentName || '—')} (${escapeHtml(sub.studentId || '—')})</td>
                </tr>`;
        }).join('');
    }

    renderQuizAttempts();
    renderSheetSubmissions();

    document.querySelectorAll('.card table tbody tr').forEach(row => {
        row.style.cursor = 'pointer';
        row.addEventListener('click', (e) => {
            if (e.target.closest('input')) return;
            row.style.backgroundColor = row.style.backgroundColor ? '' : '#f5fbfd';
        });
    });

    const savedFinal = JSON.parse(localStorage.getItem(FINAL_GRADES_KEY) || '{}');

    document.querySelectorAll('.fg-card').forEach(card => {
        const subject = card.querySelector('.fg-subject')?.textContent.trim();
        const input = card.querySelector('.fg-input');
        if (!subject || !input) return;

        if (savedFinal[subject] !== undefined) {
            input.value = savedFinal[subject];
        }

        input.addEventListener('change', () => {
            const value = input.value.trim();
            if (!value || isNaN(Number(value))) {
                alert('Please enter a valid numeric grade.');
                input.value = savedFinal[subject] || '';
                return;
            }
            savedFinal[subject] = value;
            localStorage.setItem(FINAL_GRADES_KEY, JSON.stringify(savedFinal));
        });
    });
});
