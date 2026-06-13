(function () {
    const STORAGE_KEY = 'instructorBooks';
    const listeners = new Set();

    function notify() {
        const books = getBooks();
        listeners.forEach(fn => {
            try {
                fn(books);
            } catch (err) {
                console.error('InstructorBooksState listener error:', err);
            }
        });
        return books;
    }

    function formatCreatedAt(value) {
        const d = value instanceof Date ? value : new Date(value);
        if (Number.isNaN(d.getTime())) return String(value);
        const day = String(d.getDate()).padStart(2, '0');
        const month = String(d.getMonth() + 1).padStart(2, '0');
        return `${day}/${month}/${d.getFullYear()}`;
    }

    function parseLegacyDate(value) {
        if (!value) return new Date().toISOString();
        const parts = String(value).split('/');
        if (parts.length === 3) {
            const iso = `${parts[2]}-${parts[1]}-${parts[0]}`;
            const d = new Date(iso);
            if (!Number.isNaN(d.getTime())) return d.toISOString();
        }
        const d = new Date(value);
        return Number.isNaN(d.getTime()) ? new Date().toISOString() : d.toISOString();
    }

    function normalize(book, index) {
        const id = book.id || `book-${index}`;
        const createdAt = book.createdAt || parseLegacyDate(book.uploadedIn || book.uploadDate);

        if (book.type === 'pdf' && book.title) {
            return {
                id,
                title: book.title,
                type: 'pdf',
                content: book.content || '',
                subject: book.subject || book.courseId || '',
                courseId: book.courseId || book.subject || '',
                createdBy: book.createdBy || null,
                createdAt
            };
        }

        return {
            id,
            title: book.title || book.name || 'Untitled Book',
            type: 'pdf',
            content: book.content || book.fileDataUrl || book.file || book.name || '',
            subject: book.subject || book.courseId || '',
            courseId: book.courseId || book.subject || '',
            createdBy: book.createdBy || null,
            createdAt
        };
    }

    function readRaw() {
        try {
            const raw = localStorage.getItem(STORAGE_KEY);
            if (!raw) return null;
            const list = JSON.parse(raw);
            return Array.isArray(list) ? list : [];
        } catch {
            return [];
        }
    }

    function hasPersistedStore() {
        return localStorage.getItem(STORAGE_KEY) !== null;
    }

    function getBooks() {
        const raw = readRaw();
        if (raw === null) return [];
        return raw.map(normalize);
    }

    function setBooks(list) {
        const normalized = list.map((book, index) => normalize(book, index));
        localStorage.setItem(STORAGE_KEY, JSON.stringify(normalized));
        notify();
    }

    function getBookById(id) {
        if (!id) return null;
        return getBooks().find(book => book.id === id) || null;
    }

    function readFileAsDataUrl(file) {
        return new Promise((resolve, reject) => {
            const reader = new FileReader();
            reader.onload = () => resolve(reader.result);
            reader.onerror = () => reject(reader.error);
            reader.readAsDataURL(file);
        });
    }

    function getCreatorFromSession() {
        const session = window.CampusAuth?.getSession?.() || null;
        if (!session) {
            return { userId: 'unknown', username: 'unknown', displayName: 'Instructor' };
        }
        const user = window.UsersService?.findById?.(session.userId);
        return {
            userId: session.userId || session.username,
            username: session.username,
            displayName: user
                ? UsersService.getFullName(user)
                : (session.displayName || session.username)
        };
    }

    function addBook({ title, content, createdBy, subject, courseId }) {
        const books = getBooks();
        const entry = {
            id: `book-${Date.now()}`,
            title: title.trim(),
            type: 'pdf',
            content,
            courseId: courseId || subject || '',
            subject: subject || courseId || '',
            createdBy: createdBy || getCreatorFromSession(),
            createdAt: new Date().toISOString()
        };
        books.push(entry);
        setBooks(books);
        return entry;
    }

    function removeBook(idOrTitle) {
        const books = getBooks().filter(
            book => book.id !== idOrTitle && book.title !== idOrTitle
        );
        setBooks(books);
        return books;
    }

    function subscribe(listener) {
        listeners.add(listener);
        return () => listeners.delete(listener);
    }

    function seedInitialBooks(seedList) {
        if (hasPersistedStore()) return getBooks();
        if (!seedList.length) {
            localStorage.setItem(STORAGE_KEY, JSON.stringify([]));
            notify();
            return [];
        }
        setBooks(seedList);
        return getBooks();
    }

    function getPreviewLabel(book) {
        if (book.content.startsWith('data:')) {
            return 'PDF document';
        }
        const name = book.content.split('/').pop() || book.content;
        return name || 'PDF document';
    }

    window.InstructorBooksState = {
        STORAGE_KEY,
        formatCreatedAt,
        getPreviewLabel,
        hasPersistedStore,
        getBooks,
        getBookById,
        setBooks,
        addBook,
        removeBook,
        subscribe,
        seedInitialBooks,
        readFileAsDataUrl
    };
})();
