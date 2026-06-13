document.addEventListener('DOMContentLoaded', async () => {
    await new Promise(resolve => setTimeout(resolve, 150));

    const tbody = document.querySelector('.cardBg table tbody');
    if (!tbody) return;

    const getStoredData = async (storeName) => {
        return new Promise((resolve) => {
            if (!window.db) return resolve([]);
            const tx = window.db.transaction(storeName, "readonly");
            const request = tx.objectStore(storeName).getAll();
            request.onsuccess = () => resolve(request.result);
        });
    };

    const books = await getStoredData('books');
    const sheets = await getStoredData('sheets');
    const quizzes = await getStoredData('quizzes');
    const unified = JSON.parse(localStorage.getItem('campus_materials') || '[]');

    const allData = [
        ...books.map(i => ({ ...i, type: 'book' })),
        ...sheets.map(i => ({ ...i, type: 'sheet' })),
        ...quizzes.map(i => ({ ...i, type: 'quiz' })),
        ...unified
    ];

    const path = window.location.pathname;
    const pageType = path.includes('book') ? 'book' : 
                     path.includes('sheet') ? 'sheet' : 
                     path.includes('quiz') ? 'quiz' : null;

    const urlParams = new URLSearchParams(window.location.search);
    const subjectInUrl = urlParams.get('subject');
    const studentCourses = JSON.parse(localStorage.getItem('student_enrolled_courses') || '[]');
    const role = (typeof CampusUtils !== 'undefined') ? CampusUtils.getRoleFromPath() : 'student';

    const filtered = allData.filter(item => {
        const matchesType = item.type === pageType;
        const matchesUrl = subjectInUrl ? item.subject === subjectInUrl : true;
        const matchesStudent = role === 'student' ? studentCourses.includes(item.subject) : true;
        return matchesType && matchesUrl && matchesStudent;
    });

    tbody.innerHTML = '';

    if (filtered.length === 0) {
        tbody.innerHTML = `<tr><td colspan="5" style="text-align:center;">لا توجد مواد متاحة</td></tr>`;
    } else {
        filtered.forEach((item, index) => {
            const tr = document.createElement('tr');
            tr.className = "text-capitalize";
            tr.dataset.id = item.id || '';
            tr.innerHTML = `
                <td>${String(index + 1).padStart(2, '0')}</td>
                <td>${item.title || 'Untitled'}</td>
                <td>${item.createdBy?.displayName || 'Instructor'}</td>
                <td>${item.createdAt || '--'}</td>
                <td><img src="../../assets/icons/Group 30060.png" style="cursor:pointer; width:24px;"></td>
            `;
            tbody.appendChild(tr);
        });
    }

    if (typeof CampusUtils !== 'undefined') {
        const cardBg = document.querySelector('.cardBg');
        CampusUtils.initTableSearch(cardBg);
        CampusUtils.initPagination(cardBg);
    }
});