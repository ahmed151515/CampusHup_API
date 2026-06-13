document.addEventListener('DOMContentLoaded', () => {
    const content = document.querySelector('.instructorInfo_content');
    const pageText = document.querySelector('.page-text');
    const prevNav = document.querySelector('.pages-section .nav-btn:first-child');
    const nextNav = document.querySelector('.pages-section .nav-btn:last-child');
    const zoomOut = document.querySelector('.zoom-capsule .zoom-btn:first-child');
    const zoomIn = document.querySelector('.zoom-capsule .zoom-btn:last-child');

    if (!content) return;

    let currentPage = 1;
    const totalPages = 10;
    let zoomLevel = 100;

    let viewMeta = JSON.parse(localStorage.getItem('instructorViewDocument') || localStorage.getItem('studentViewDocument') || 'null');

    if (viewMeta?.id && viewMeta.type === 'book' && window.ContentCatalog) {
        const book = ContentCatalog.getBooks().find(b => b.id === viewMeta.id);
        if (book) {
            viewMeta = { ...viewMeta, title: book.title || viewMeta.title, content: book.content || viewMeta.content };
        }
    }
    if (viewMeta?.id && viewMeta.type === 'sheet' && window.ContentCatalog) {
        const sheet = ContentCatalog.getSheets().find(s => s.id === viewMeta.id);
        if (sheet) {
            viewMeta = {
                ...viewMeta,
                title: sheet.title || viewMeta.title,
                content: sheet.content || viewMeta.content,
                sheetType: sheet.type || viewMeta.sheetType
            };
        }
    }

    const title = viewMeta && viewMeta.title ? viewMeta.title : 'Document Preview';

    if (viewMeta?.content && viewMeta.type === 'book' && String(viewMeta.content).startsWith('data:')) {
        content.innerHTML = `<iframe src="${viewMeta.content}" title="${title}" style="width:100%;min-height:70vh;border:none;"></iframe>`;
    } else if (viewMeta?.content && viewMeta.type === 'sheet') {
        if (viewMeta.sheetType === 'pdf' && String(viewMeta.content).startsWith('data:')) {
            content.innerHTML = `<iframe src="${viewMeta.content}" title="${title}" style="width:100%;min-height:70vh;border:none;"></iframe>`;
        } else {
            content.innerHTML = viewMeta.content;
        }
    } else if (!content.textContent.trim()) {
        content.innerHTML = `
            <h3 style="margin-bottom:12px;color:#333;">${title}</h3>
            <p style="color:#666;line-height:1.6;">This is a frontend preview area for ${title}. Content will be connected to the backend later.</p>`;
    }

    const updatePageLabel = () => {
        if (pageText) {
            pageText.textContent = `Page ${currentPage} of ${totalPages}`;
        }
    };

    updatePageLabel();

    prevNav?.addEventListener('click', () => {
        if (currentPage > 1) {
            currentPage--;
            updatePageLabel();
        }
    });

    nextNav?.addEventListener('click', () => {
        if (currentPage < totalPages) {
            currentPage++;
            updatePageLabel();
        }
    });

    zoomOut?.addEventListener('click', () => {
        zoomLevel = Math.max(50, zoomLevel - 25);
        content.style.zoom = (zoomLevel / 100).toString();
    });

    zoomIn?.addEventListener('click', () => {
        zoomLevel = Math.min(200, zoomLevel + 25);
        content.style.zoom = (zoomLevel / 100).toString();
    });

    const path = window.location.pathname.replace(/\\/g, '/');
    const pageName = path.split('/').pop() || '';

    const getListPage = () => {
        if (path.includes('/pages/student/')) {
            return 'sheets.html';
        }

        const type = viewMeta && viewMeta.type ? viewMeta.type : '';
        if (type === 'sheet') return 'sheet-list.html';
        if (type === 'book') return 'book-list.html';
        if (pageName === 'assignments.html') return 'subject-list.html';
        if (pageName === 'sheets.html') return 'sheet-list.html';
        if (pageName === 'books.html') return 'book-list.html';
        return 'book-list.html';
    };

    if (pageText) {
        pageText.style.cursor = 'pointer';
        pageText.title = 'Double-click to return to list';
        pageText.addEventListener('dblclick', () => {
            window.location.href = getListPage();
        });
    }

    const toolbar = document.querySelector('.custom-toolbar');
    if (toolbar && path.includes('/pages/instructor/')) {
        const tabs = [
            { label: 'Books', page: 'books.html', type: 'book' },
            { label: 'Sheets', page: 'sheets.html', type: 'sheet' },
            { label: 'Assignments', page: 'assignments.html', type: 'assignment' }
        ];
        tabs.forEach(tab => {
            if (pageName === tab.page) return;
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.textContent = tab.label;
            btn.style.cssText = 'margin:0 6px;padding:4px 10px;border:1px solid #dadce0;border-radius:6px;background:#fff;cursor:pointer;font-size:12px;';
            btn.addEventListener('click', () => {
                localStorage.setItem('instructorViewDocument', JSON.stringify({
                    type: tab.type,
                    title: tab.label
                }));
                window.location.href = tab.page;
            });
            toolbar.insertBefore(btn, toolbar.firstChild);
        });
    }
});
