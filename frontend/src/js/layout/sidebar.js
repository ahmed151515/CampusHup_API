function initCampusHubNavigation() {
    const sidebar = document.querySelector('.sideBar') || document.querySelector('.sidebar');
    if (!sidebar || sidebar.dataset.navBound === 'true') return;
    sidebar.dataset.navBound = 'true';

    sidebar.querySelectorAll('.sideBar-item').forEach(item => {
        item.addEventListener('click', function () {
            const label = (this.querySelector('p')?.textContent || this.textContent).trim().toLowerCase();

            if (label.includes('logout')) {
                if (typeof CampusHub !== 'undefined') {
                    CampusHub.showConfirm('Are you sure you want to logout?', () => {
                        CampusHub.performApiLogout();
                    });
                }
                return;
            }

            let targetPage = '';
            
            if (label.includes('dashboard')) targetPage = 'dashboard.html';
            else if (label.includes('student')) targetPage = 'students-list.html';
            else if (label.includes('material tree')) targetPage = 'material-tree.html';
            else if (label.includes('subject registration')) targetPage = 'subject-registration.html';
            else if (label.includes('attendance')) targetPage = 'attendance.html';
            else if (label.includes('instructor')) targetPage = 'instructors-list.html';
            else if (label.includes('community')) targetPage = 'community.html';
            else if (label.includes('subject')) targetPage = 'subjects-list.html';
            else if (label.includes('grade')) targetPage = 'grades.html';
            else if (label.includes('schedule')) targetPage = 'schedule.html';

            if (targetPage) {
                sidebar.querySelectorAll('.sideBar-item').forEach(el => el.classList.remove('active'));
                this.classList.add('active');
                
                window.location.href = targetPage;
            }
        });
    });
}

document.addEventListener('DOMContentLoaded', initCampusHubNavigation);

