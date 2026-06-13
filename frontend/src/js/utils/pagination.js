window.currentPage = 1;
window.rowsPerPage = 5;

function getCurrentTableBody() {
    const tableBody = document.querySelector("table tbody");
    return tableBody;
}

window.refreshTable = function () {
    const tableBody = getCurrentTableBody();
    if (!tableBody) return;

    const allRows = Array.from(tableBody.querySelectorAll("tr"));
    const filteredRows = allRows.filter(
        row => !row.classList.contains("hidden-by-search")
    );

    const totalPages = Math.ceil(filteredRows.length / window.rowsPerPage) || 1;

    if (window.currentPage > totalPages) {
        window.currentPage = totalPages;
    }

    if (window.currentPage < 1) {
        window.currentPage = 1;
    }

    const start = (window.currentPage - 1) * window.rowsPerPage;
    const end = start + window.rowsPerPage;

    allRows.forEach(row => {
        row.style.display = "none";
    });

    filteredRows.forEach((row, index) => {
        if (index >= start && index < end) {
            row.style.display = "";
        }

        const firstCell = row.querySelector("td:first-child");

        if (
            firstCell &&
            !isNaN(firstCell.textContent.trim()) &&
            firstCell.textContent.trim() !== ""
        ) {
            const num = index + 1;
            firstCell.textContent = num < 10 ? `0${num}` : num;
        }
    });

    const pageInfo = document.getElementById("pageInfo");
    const prevBtn = document.getElementById("prevBtn");
    const nextBtn = document.getElementById("nextBtn");

    if (pageInfo) {
        pageInfo.textContent = `Page ${window.currentPage} of ${totalPages}`;
    }

    if (prevBtn) {
        prevBtn.disabled = window.currentPage === 1;
    }

    if (nextBtn) {
        nextBtn.disabled = window.currentPage === totalPages;
    }
};

window.bindPaginationControls = function () {
    const prevBtn = document.getElementById("prevBtn");
    const nextBtn = document.getElementById("nextBtn");

    if (prevBtn) {
        prevBtn.onclick = () => {
            if (window.currentPage > 1) {
                window.currentPage--;
                window.refreshTable();
            }
        };
    }

    if (nextBtn) {
        nextBtn.onclick = () => {
            const tableBody = getCurrentTableBody();
            if (!tableBody) return;

            const filteredRows = Array.from(
                tableBody.querySelectorAll("tr")
            ).filter(row => !row.classList.contains("hidden-by-search"));

            const totalPages =
                Math.ceil(filteredRows.length / window.rowsPerPage) || 1;

            if (window.currentPage < totalPages) {
                window.currentPage++;
                window.refreshTable();
            }
        };
    }
};

document.addEventListener("DOMContentLoaded", () => {
    bindPaginationControls();

    setTimeout(() => {
        refreshTable();
    }, 100);
});