window.addEventListener('load', () => {
    const session = window.CampusAuth ? window.CampusAuth.getSession() : null;
    const subjectsGrid = document.getElementById('subjectsGrid');

    if (session && session.user && session.user.subjects && subjectsGrid) {
        subjectsGrid.innerHTML = '';
        
        session.user.subjects.forEach((subject, index) => {
            const colorClass = index % 2 === 0 ? 'blue' : 'green';
            const card = document.createElement('div');
            card.className = `sub-card ${colorClass}`;
            card.innerHTML = `
                <div class="sub-header">${subject}</div>
                <div class="sub-footer">
                    <div class="nav-link" data-type="book">Books</div>
                    <div class="nav-link" data-type="sheet">Sheets</div>
                    <div class="nav-link" data-type="quiz">Quizzes</div>
                </div>
            `;
            subjectsGrid.appendChild(card);
        });

        subjectsGrid.addEventListener('click', (e) => {
            if (e.target.classList.contains('nav-link')) {
                const type = e.target.getAttribute('data-type'); 
                const subjectTitle = e.target.closest('.sub-card').querySelector('.sub-header').textContent.trim();
                
                window.location.href = `${type}s-list.html?subject=${encodeURIComponent(subjectTitle)}`;
            }
        });
    }
});