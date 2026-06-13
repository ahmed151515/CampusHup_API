/**
 * Quiz / assignment storage linked to instructor accounts.
 */
const QuizzesService = (function () {
    function getAll() {
        const list = CampusStorage.get(STORAGE_KEYS.QUIZZES, []);
        return Array.isArray(list) ? list : [];
    }

    function saveAll(quizzes) {
        CampusStorage.set(STORAGE_KEYS.QUIZZES, quizzes);
        return quizzes;
    }

    function getCreatorFromSession() {
        const session = window.CampusAuth?.getSession?.() || null;
        if (!session?.userId) {
            return {
                userId: session?.username || 'unknown',
                username: session?.username || 'unknown',
                displayName: session?.displayName || session?.username || 'Instructor'
            };
        }
        const user = UsersService.findById(session.userId);
        return {
            userId: session.userId,
            username: session.username,
            displayName: user ? UsersService.getFullName(user) : session.displayName || session.username
        };
    }

    function add(quiz) {
        const entry = {
            id: `quiz-${Date.now()}`,
            title: (quiz.title || 'Untitled Quiz').trim(),
            subjectTitle: (quiz.subjectTitle || quiz.title || 'General').trim(),
            courseId: (quiz.courseId || quiz.subjectTitle || quiz.subject || 'General').trim(),
            questions: Array.isArray(quiz.questions) ? quiz.questions : [],
            startDate: quiz.startDate || '',
            endDate: quiz.endDate || '',
            duration: quiz.duration || '30 minutes',
            createdBy: quiz.createdBy || getCreatorFromSession(),
            createdAt: new Date().toISOString()
        };
        const quizzes = getAll();
        quizzes.push(entry);
        saveAll(quizzes);
        return entry;
    }

    function remove(id) {
        saveAll(getAll().filter(q => q.id !== id));
    }

    function getForStudents() {
        return getAll();
    }

    function getById(id) {
        return getAll().find(q => q.id === id) || null;
    }

    return {
        getAll,
        saveAll,
        add,
        remove,
        getForStudents,
        getById,
        getCreatorFromSession
    };
})();

window.QuizzesService = QuizzesService;
