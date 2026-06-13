/**
 * Read instructor-uploaded content for student views (single source: localStorage keys).
 */
const ContentCatalog = {
    getBooks() {
        if (window.InstructorBooksState) {
            return InstructorBooksState.getBooks();
        }
        return this._readList('instructorBooks');
    },

    getSheets() {
        if (window.InstructorSheetsState) {
            return InstructorSheetsState.getSheets();
        }
        return this._readList('instructorSheets');
    },

    getQuizzes() {
        const quizzes = [];

        if (window.QuizzesService) {
            quizzes.push(...QuizzesService.getForStudents());
        } else {
            quizzes.push(...this._readList('campusHub_quizzes'));
        }

        try {
            const legacy = JSON.parse(localStorage.getItem('quizzes') || '[]');
            legacy.forEach(q => {
                if (!quizzes.some(existing => existing.id === q.id)) {
                    quizzes.push({
                        ...q,
                        subjectTitle: q.subjectTitle || q.subject || 'General'
                    });
                }
            });
        } catch {
            /* ignore */
        }

        return quizzes;
    },

    getBooksForStudent(student) {
        if (!window.StudentAccess) return this.getBooks();
        return StudentAccess.filterByRegisteredCourses(this.getBooks(), student);
    },

    getSheetsForStudent(student) {
        if (!window.StudentAccess) return this.getSheets();
        return StudentAccess.filterByRegisteredCourses(this.getSheets(), student);
    },

    getQuizzesForStudent(student) {
        if (!window.StudentAccess) return this.getQuizzes();
        return StudentAccess.filterByRegisteredCourses(this.getQuizzes(), student);
    },

    _readList(key) {
        let raw = null;
        if (window.CampusHub) {
            raw = CampusHub.getStorage(key, []);
        } else {
            try {
                raw = JSON.parse(localStorage.getItem(key) || '[]');
            } catch {
                raw = [];
            }
        }
        return Array.isArray(raw) ? raw : [];
    }
};

window.ContentCatalog = ContentCatalog;
