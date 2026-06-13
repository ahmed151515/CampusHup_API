document.addEventListener('DOMContentLoaded', () => {
    if (!document.querySelector('style[data-search-hidden]')) {
        const style = document.createElement('style');
        style.setAttribute('data-search-hidden', 'true');
        style.textContent = '.hidden-by-search { display: none !important; }';
        document.head.appendChild(style);
    }

    const searchInput = document.querySelector('.basic_info2 input[type="search"]');
    const tableBody = document.querySelector('.students-table tbody');

    if (!searchInput || !tableBody) return;

    searchInput.addEventListener('input', (e) => {
        const term = e.target.value.toLowerCase();
        const rows = tableBody.querySelectorAll('tr');

        rows.forEach(row => {
            const text = row.textContent.toLowerCase();
            if (text.includes(term)) {
                row.classList.remove('hidden-by-search');
            } else {
                row.classList.add('hidden-by-search');
            }
        });

        window.currentPage = 1;
        if (typeof window.refreshTable === 'function') {
            window.refreshTable();
        }
        if (typeof window.updateLegacyPageInfo === 'function') {
            window.updateLegacyPageInfo();
        }
    });
});
