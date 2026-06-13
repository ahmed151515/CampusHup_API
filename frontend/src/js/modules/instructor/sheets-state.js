(function () {
    const STORAGE_KEY = 'instructorSheets';
    const listeners = new Set();

    function notify() {
        const sheets = getSheets();
        listeners.forEach(fn => {
            try {
                fn(sheets);
            } catch (err) {
                console.error('InstructorSheetsState listener error:', err);
            }
        });
        return sheets;
    }

    function formatCreatedAt(value) {
        const d = value instanceof Date ? value : new Date(value);
        if (Number.isNaN(d.getTime())) return String(value);
        const day = String(d.getDate()).padStart(2, '0');
        const month = String(d.getMonth() + 1).padStart(2, '0');
        return `${day}/${month}/${d.getFullYear()}`;
    }

    function stripHtml(html) {
        const tmp = document.createElement('div');
        tmp.innerHTML = html;
        return (tmp.textContent || tmp.innerText || '').trim();
    }

    function getTextSnippet(content, maxLen = 60) {
        const plain = stripHtml(content).replace(/\s+/g, ' ');
        if (!plain) return 'Empty text sheet';
        return plain.length > maxLen ? `${plain.slice(0, maxLen)}…` : plain;
    }

    function normalize(sheet, index) {
        const createdAt = sheet.createdAt || sheet.uploadDate || sheet.startsIn || new Date().toISOString();
        const id = sheet.id || `sheet-${index}`;

        if (sheet.type === 'text' || sheet.type === 'pdf') {
            return {
                id,
                title: sheet.title || 'Untitled Sheet',
                type: sheet.type,
                content: sheet.content || '',
                subject: sheet.subject || sheet.courseId || '',
                courseId: sheet.courseId || sheet.subject || '',
                createdBy: sheet.createdBy || null,
                createdAt
            };
        }

        if (sheet.fileDataUrl || (sheet.file && sheet.file !== '—' && sheet.file !== 'text-input.html')) {
            return {
                id,
                title: sheet.title || sheet.name || 'Untitled Sheet',
                type: 'pdf',
                content: sheet.fileDataUrl || sheet.content || sheet.file || '',
                subject: sheet.subject || sheet.courseId || '',
                courseId: sheet.courseId || sheet.subject || '',
                createdBy: sheet.createdBy || null,
                createdAt
            };
        }

        if (sheet.textContent) {
            return {
                id,
                title: sheet.title || sheet.name || 'Untitled Sheet',
                type: 'text',
                content: sheet.textContent,
                subject: sheet.subject || sheet.courseId || '',
                courseId: sheet.courseId || sheet.subject || '',
                createdBy: sheet.createdBy || null,
                createdAt
            };
        }

        const isPdfName = /\.pdf$/i.test(sheet.file || '');
        return {
            id,
            title: sheet.title || sheet.name || 'Untitled Sheet',
            type: isPdfName ? 'pdf' : 'text',
            content: sheet.content || sheet.textContent || sheet.file || '',
            subject: sheet.subject || sheet.courseId || '',
            courseId: sheet.courseId || sheet.subject || '',
            createdBy: sheet.createdBy || null,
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

    function getSheets() {
        const raw = readRaw();
        if (raw === null) return [];
        return raw.map(normalize);
    }

    function setSheets(list) {
        const normalized = list.map((sheet, index) => normalize(sheet, index));
        localStorage.setItem(STORAGE_KEY, JSON.stringify(normalized));
        notify();
    }

    function getSheetById(id) {
        if (!id) return null;
        return getSheets().find(sheet => sheet.id === id) || null;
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

    function addSheet({ title, type, content, createdBy, subject, courseId }) {
        const sheets = getSheets();
        const entry = {
            id: `sheet-${Date.now()}`,
            title: title.trim(),
            type,
            content,
            courseId: courseId || subject || '',
            subject: subject || courseId || '',
            createdBy: createdBy || getCreatorFromSession(),
            createdAt: new Date().toISOString()
        };
        sheets.push(entry);
        setSheets(sheets);
        return entry;
    }

    function removeSheet(idOrTitle) {
        const sheets = getSheets().filter(
            sheet => sheet.id !== idOrTitle && sheet.title !== idOrTitle
        );
        setSheets(sheets);
        return sheets;
    }

    function subscribe(listener) {
        listeners.add(listener);
        return () => listeners.delete(listener);
    }

    function seedInitialSheets(seedList) {
        if (hasPersistedStore()) return getSheets();
        if (!seedList.length) {
            localStorage.setItem(STORAGE_KEY, JSON.stringify([]));
            notify();
            return [];
        }
        setSheets(seedList);
        return getSheets();
    }

    function getPreviewLabel(sheet) {
        if (sheet.type === 'pdf') {
            if (sheet.content.startsWith('data:')) {
                return 'PDF document';
            }
            return sheet.content.split('/').pop() || 'PDF document';
        }
        return getTextSnippet(sheet.content);
    }

    window.InstructorSheetsState = {
        STORAGE_KEY,
        formatCreatedAt,
        getTextSnippet,
        getPreviewLabel,
        hasPersistedStore,
        getSheets,
        getSheetById,
        setSheets,
        addSheet,
        removeSheet,
        subscribe,
        seedInitialSheets,
        readFileAsDataUrl
    };
})();
