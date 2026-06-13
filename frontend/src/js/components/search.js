document.addEventListener('DOMContentLoaded', () => {
    if (window.CampusHub) CampusHub.ensureHiddenSearchStyle();
    else if (!document.querySelector('style[data-hidden-search]')) {
        const style = document.createElement('style');
        style.setAttribute('data-hidden-search', 'true');
        style.textContent = '.hidden-by-search { display: none !important; }';
        document.head.appendChild(style);
    }

    function bindSearch(input, tableBody, matcher) {
        if (!input || !tableBody) return;
        input.addEventListener('input', (e) => {
            const term = e.target.value.toLowerCase();
            tableBody.querySelectorAll('tr').forEach(row => {
                row.classList.toggle('hidden-by-search', !matcher(row, term));
            });
            window.currentPage = 1;
            if (typeof window.refreshTable === 'function') window.refreshTable();
        });
    }

    const studentSearch = document.getElementById('searchInput');
    const tableBody = document.querySelector('.students-table tbody');

    if (studentSearch && tableBody) {
        bindSearch(studentSearch, tableBody, (row, term) => {
            const name = row.querySelector('td:nth-child(2)')?.textContent.toLowerCase() || '';
            const id = row.querySelector('td:nth-child(3)')?.textContent.toLowerCase() || '';
            return name.includes(term) || id.includes(term);
        });
    }

    const instructorSearch = document.querySelector('.basic_info2 input[type="search"]');
    if (instructorSearch && tableBody && instructorSearch !== studentSearch) {
        bindSearch(instructorSearch, tableBody, (row, term) => {
            const name = row.querySelector('td:nth-child(2)')?.textContent.toLowerCase() || '';
            const major = row.querySelector('td:nth-child(3)')?.textContent.toLowerCase() || '';
            return name.includes(term) || major.includes(term);
        });
    }
});
