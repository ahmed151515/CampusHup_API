/**
 * First-run seeding and legacy data migration.
 */
const CampusBootstrap = {
    init() {
        if (!window.UsersService || !window.CampusStorage) return;

        UsersService.upsertFromLegacy();
        UsersService.ensureDefaultAdmin();
        this.ensureDemoAccounts();
        this.attachCreatorToLegacyContent();
        this.migrateLegacyQuizzes();
    },

    migrateLegacyQuizzes() {
        if (!window.QuizzesService) return;

        const legacy = CampusStorage.get('quizzes', []) || [];
        if (!legacy.length) return;

        const current = QuizzesService.getAll();
        const ids = new Set(current.map(q => q.id));
        let changed = false;

        legacy.forEach(q => {
            if (ids.has(q.id)) return;
            current.push({
                id: q.id,
                title: q.title || 'Quiz',
                subjectTitle: q.subjectTitle || q.subject || 'General',
                courseId: q.courseId || q.subject || q.subjectTitle || 'General',
                questions: Array.isArray(q.questions) ? q.questions : [],
                startDate: q.startDate || '',
                endDate: q.endDate || '',
                duration: q.duration || '30 minutes',
                createdBy: q.createdBy || { userId: 'legacy', username: 'legacy', displayName: 'Instructor' },
                createdAt: q.createdAt || new Date().toISOString()
            });
            ids.add(q.id);
            changed = true;
        });

        if (changed) QuizzesService.saveAll(current);
    },

    ensureDemoAccounts() {
        if (!UsersService.getByRole('instructor').length) {
            UsersService.create({
                role: 'instructor',
                username: 'instructor',
                password: 'Instruct1',
                firstName: 'Demo',
                lastName: 'Instructor',
                phone: '0100000000',
                major: 'Computer Science'
            });
        }
        if (!UsersService.getByRole('student').length) {
            UsersService.create({
                role: 'student',
                username: 'student',
                password: 'Student123',
                firstName: 'Demo',
                lastName: 'Student',
                phone: '0100000001',
                address: 'Campus'
            });
        }
    },

    attachCreatorToLegacyContent() {
        const unknown = { userId: 'legacy', username: 'legacy', displayName: 'Instructor' };

        if (window.InstructorBooksState) {
            const books = InstructorBooksState.getBooks();
            let changed = false;
            const patched = books.map(book => {
                if (book.createdBy) return book;
                changed = true;
                return { ...book, createdBy: unknown };
            });
            if (changed) InstructorBooksState.setBooks(patched);
        }

        if (window.InstructorSheetsState) {
            const sheets = InstructorSheetsState.getSheets();
            let changed = false;
            const patched = sheets.map(sheet => {
                if (sheet.createdBy) return sheet;
                changed = true;
                return { ...sheet, createdBy: unknown };
            });
            if (changed) InstructorSheetsState.setSheets(patched);
        }
    }
};

window.CampusBootstrap = CampusBootstrap;
