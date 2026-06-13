const CampusUtils = {
    debounce(fn, delay = 300) {
        let timer;
        return (...args) => {
            clearTimeout(timer);
            timer = setTimeout(() => fn.apply(null, args), delay);
        };
    },

    normalizeText(value) {
        return (value || '').toString().trim().toLowerCase();
    },

    getLinkLabel(anchor) {
        return this.normalizeText(anchor.textContent.replace(/\s+/g, ' '));
    },

    getRoleFromPath() {
        const path = window.location.pathname.replace(/\\/g, '/').toLowerCase();
        if (path.includes('/admin/')) return 'admin';
        if (path.includes('/instructor/')) return 'instructor';
        if (path.includes('/student/')) return 'student';
        return null;
    },
    

    getCurrentPageName() {
        const parts = window.location.pathname.replace(/\\/g, '/').split('/');
        return parts[parts.length - 1] || '';
    },

    scopeSearchInputs(root = document) {
        return Array.from(root.querySelectorAll('input[type="search"], input[name="searchValue"]'));
    },

    filterTableRows(table, query) {
        if (!table) return;
        const tbody = table.querySelector('tbody');
        if (!tbody) return;
        const normalizedQuery = this.normalizeText(query);
        Array.from(tbody.querySelectorAll('tr')).forEach((row) => {
            const text = this.normalizeText(row.textContent);
            row.style.display = !normalizedQuery || text.includes(normalizedQuery) ? '' : 'none';
        });
    },

    initTableSearch(container = document) {
        const table = container.querySelector('table');
        if (!table) return;

        this.scopeSearchInputs(container).forEach((input) => {
            input.addEventListener('input', this.debounce((event) => {
                this.filterTableRows(table, event.target.value);
            }));
        });
    },

    initPagination(container = document, rowsPerPage = 10) {
        const table = container.querySelector('table');
        const footer = container.querySelector('footer');
        if (!table || !footer) return;

        const tbody = table.querySelector('tbody');
        if (!tbody) return;

        const rows = Array.from(tbody.querySelectorAll('tr'));
        const pageLabel = footer.querySelector('span');
        const prevBtn = footer.querySelector('button.text-capitalize');
        const nextBtn = footer.querySelector('.text-end button, .col.text-end button');

        if (!pageLabel || rows.length === 0) return;

        const totalPages = Math.max(1, Math.ceil(rows.length / rowsPerPage));
        let currentPage = 1;

        const renderPage = () => {
            pageLabel.textContent = ` Page ${currentPage} of ${totalPages} `;
            const start = (currentPage - 1) * rowsPerPage;
            const end = start + rowsPerPage;
            rows.forEach((row, index) => {
                row.style.display = index >= start && index < end ? '' : 'none';
            });
        };

        if (prevBtn) {
            prevBtn.addEventListener('click', () => {
                if (currentPage > 1) {
                    currentPage -= 1;
                    renderPage();
                }
            });
        }

        if (nextBtn) {
            nextBtn.addEventListener('click', () => {
                if (currentPage < totalPages) {
                    currentPage += 1;
                    renderPage();
                }
            });
        }

        renderPage();
    },

    initDeleteActions(container = document) {
        container.querySelectorAll('img[alt="Delete Icon"], img[alt*="Delete"]').forEach((icon) => {
            icon.style.cursor = 'pointer';
            icon.addEventListener('click', () => {
                const row = icon.closest('tr');
                if (row && window.confirm('Are you sure you want to delete this item?')) {
                    row.remove();
                }
            });
        });
    },

    validateDate(value) {
        const pattern = /^(\d{2})\/(\d{2})\/(\d{4})$/;
        const match = (value || '').trim().match(pattern);
        if (!match) return false;
        const day = Number(match[1]);
        const month = Number(match[2]);
        const year = Number(match[3]);
        const date = new Date(year, month - 1, day);
        return date.getFullYear() === year && date.getMonth() === month - 1 && date.getDate() === day;
    }
};

window.CampusUtils = CampusUtils;

(function bootCampusGuard() {
    const path = window.location.pathname.replace(/\\/g, '/').toLowerCase();
    if (!/\/pages\/(admin|instructor|student)\//.test(path)) return;
    if (/login\.html$/i.test(path)) return;

    const current = document.currentScript;
    if (!current?.src) return;
    const base = current.src.replace(/[^/]+$/, '');

    function loadScript(src) {
        return new Promise((resolve, reject) => {
            if (document.querySelector(`script[src="${src}"]`)) {
                resolve();
                return;
            }
            const el = document.createElement('script');
            el.src = src;
            el.onload = () => resolve();
            el.onerror = reject;
            document.head.appendChild(el);
        });
    }

    loadScript(`${base}services/load-services.js`)
        .then(() => loadScript(`${base}auth.js`))
        .catch(() => {});
})();
function hideLoader() {
    const loader = document.getElementById('loader');
    if (loader) {
        loader.classList.add('loader-hidden');
    }
}

window.addEventListener('load', hideLoader);
