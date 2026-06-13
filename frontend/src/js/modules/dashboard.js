document.addEventListener('DOMContentLoaded', () => {
    const searchInput = document.querySelector('header input[type="search"], header input[name="searchValue"]');
    const table = document.querySelector('table');

    if (searchInput && table) {
        searchInput.addEventListener('input', CampusUtils.debounce((event) => {
            CampusUtils.filterTableRows(table, event.target.value);
        }));
    }
});
