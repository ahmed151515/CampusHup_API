/**
 * Sheet submissions and quiz attempts storage.
 */
const SubmissionsService = (function () {
    function readList(key) {
        if (window.CampusStorage) {
            const list = CampusStorage.get(key, []);
            return Array.isArray(list) ? list : [];
        }
        try {
            const raw = localStorage.getItem(key);
            return raw ? JSON.parse(raw) : [];
        } catch {
            return [];
        }
    }

    function writeList(key, list) {
        if (window.CampusStorage) {
            CampusStorage.set(key, list);
        } else {
            localStorage.setItem(key, JSON.stringify(list));
        }
    }

    function getSheetSubmissions() {
        return readList(STORAGE_KEYS.SHEET_SUBMISSIONS);
    }

    function saveSheetSubmissions(list) {
        writeList(STORAGE_KEYS.SHEET_SUBMISSIONS, list);
        return list;
    }

    function addSheetSubmission(entry) {
        const list = getSheetSubmissions();
        list.push({
            sheetId: entry.sheetId,
            studentId: entry.studentId,
            studentName: entry.studentName,
            answers: entry.answers,
            timestamp: entry.timestamp || new Date().toISOString()
        });
        return saveSheetSubmissions(list);
    }

    function getSheetSubmissionsBySheetId(sheetId) {
        return getSheetSubmissions().filter(s => s.sheetId === sheetId);
    }

    function getQuizAttempts() {
        migrateLegacyQuizAttempts();
        return readList(STORAGE_KEYS.QUIZ_ATTEMPTS);
    }

    function saveQuizAttempts(list) {
        writeList(STORAGE_KEYS.QUIZ_ATTEMPTS, list);
        writeList(STORAGE_KEYS.QUIZ_ATTEMPTS_LEGACY, list);
        return list;
    }

    function addQuizAttempt(entry) {
        const list = getQuizAttempts();
        list.push({
            quizId: entry.quizId,
            studentId: entry.studentId,
            studentName: entry.studentName,
            answers: entry.answers,
            score: entry.score,
            timestamp: entry.timestamp || new Date().toISOString()
        });
        return saveQuizAttempts(list);
    }

    function getQuizAttemptsByQuizId(quizId) {
        return getQuizAttempts().filter(a => a.quizId === quizId);
    }

    function migrateLegacyQuizAttempts() {
        const current = readList(STORAGE_KEYS.QUIZ_ATTEMPTS);
        if (current.length) return current;

        const legacy = readList(STORAGE_KEYS.QUIZ_ATTEMPTS_LEGACY);
        if (!legacy.length) return [];

        const migrated = legacy.map(item => ({
            quizId: item.quizId,
            studentId: item.studentId || '',
            studentName: item.studentName || 'Student',
            answers: item.answers || [{
                question: item.question || '',
                selectedIndex: item.selectedIndex,
                correctIndex: item.correctIndex
            }],
            score: item.score,
            timestamp: item.date || item.timestamp || new Date().toISOString()
        }));

        saveQuizAttempts(migrated);
        return migrated;
    }

    return {
        getSheetSubmissions,
        saveSheetSubmissions,
        addSheetSubmission,
        getSheetSubmissionsBySheetId,
        getQuizAttempts,
        saveQuizAttempts,
        addQuizAttempt,
        getQuizAttemptsByQuizId,
        migrateLegacyQuizAttempts
    };
})();

window.SubmissionsService = SubmissionsService;
