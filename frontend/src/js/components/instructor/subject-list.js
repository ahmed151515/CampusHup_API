const STORAGE_KEY = 'instructorSubjectList';

function parseRow(row) {
    const cells = row.cells;
    return {
        name: cells[1].textContent.trim(),
        code: cells[2].textContent.trim(),
        hours: cells[3].textContent.trim()
    };
}

function createSubjectRow(subject) {
    const tr = document.createElement('tr');
    tr.innerHTML = `
        <td>--</td>
        <td>${subject.name}</td>
        <td>${subject.code}</td>
        <td>${subject.hours}</td>
        <td><div class="action-icons">
            <img src="../../assets/images/Book.svg" alt="" class="action-book" style="cursor:pointer">
            <img src="../../assets/images/clipboard.svg" alt="" class="action-sheet" style="cursor:pointer">
            <img src="../../assets/images/Group_duotone_fill.svg" alt="" class="action-students" style="cursor:pointer">
            <img src="../../assets/images/new.svg" alt="" class="action-edit" style="cursor:pointer">
        </div></td>`;
    return tr;
}

function seedFromTable() {
    const tableBody = document.querySelector('.students-table tbody');
    if (!tableBody) return [];

    const rows = Array.from(tableBody.querySelectorAll('tr'));
    return rows.map(parseRow);
}

document.addEventListener('DOMContentLoaded', () => {
    const tableBody = document.querySelector('.students-table tbody');
    if (!tableBody) return;

    let list = JSON.parse(localStorage.getItem(STORAGE_KEY)) || [];
    if (!list.length) {
        list = seedFromTable();
        localStorage.setItem(STORAGE_KEY, JSON.stringify(list));
    }

    const renderTable = () => {
        tableBody.innerHTML = '';
        list.forEach(subject => {
            tableBody.appendChild(createSubjectRow(subject));
        });
        if (typeof window.refreshTable === 'function') {
            window.refreshTable();
        }
        if (typeof window.updateLegacyPageInfo === 'function') {
            window.updateLegacyPageInfo();
        }
    };

    renderTable();

    const adminSubjects = JSON.parse(localStorage.getItem('allSubjects')) || [];
    adminSubjects.forEach(subject => {
        const exists = list.some(item => item.name === subject.name);
        if (!exists) {
            list.push({
                name: subject.name,
                code: subject.code,
                hours: subject.hours
            });
        }
    });
    localStorage.setItem(STORAGE_KEY, JSON.stringify(list));
    renderTable();

    window.currentPage = 1;
    window.bindLegacyPagination();
    if (typeof window.refreshTable === 'function') {
        window.refreshTable();
    }

    tableBody.addEventListener('click', (e) => {
        const row = e.target.closest('tr');
        if (!row) return;

        if (e.target.classList.contains('action-book')) {
            window.location.href = 'book-list.html';
        }
        if (e.target.classList.contains('action-sheet')) {
            window.location.href = 'sheet-list.html';
        }
        if (e.target.classList.contains('action-students')) {
            window.location.href = 'students-list.html';
        }
        if (e.target.classList.contains('action-edit')) {
            const isEditing = row.classList.contains('editing-row');
            if (!isEditing) {
                row.classList.add('editing-row');
                row.dataset.subjectName = row.cells[1].textContent.trim();
                for (let i = 1; i <= 3; i++) {
                    const cell = row.cells[i];
                    const value = cell.textContent.trim();
                    cell.innerHTML = `<input type="text" value="${value}" style="width:90%;padding:4px;border:1px solid #32A0C2;border-radius:4px;">`;
                }
                e.target.style.filter = 'hue-rotate(180deg)';
            } else {
                const inputs = row.querySelectorAll('input');
                const isEmpty = Array.from(inputs).some(input => !input.value.trim());
                if (isEmpty) {
                    alert('Please fill all fields before saving.');
                    return;
                }
                const oldName = row.dataset.subjectName;
                const updated = {
                    name: inputs[0].value.trim(),
                    code: inputs[1].value.trim(),
                    hours: inputs[2].value.trim()
                };
                const index = list.findIndex(item => item.name === oldName);
                if (index !== -1) {
                    list[index] = updated;
                    localStorage.setItem(STORAGE_KEY, JSON.stringify(list));
                }
                row.classList.remove('editing-row');
                e.target.style.filter = 'none';
                renderTable();
            }
        }
    });
});
