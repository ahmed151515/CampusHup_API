document.querySelectorAll('.sideBar-item').forEach(item => {
    item.addEventListener('click', function() {
        const page = this.getAttribute('data-page');
        
        const routes = {
            'dashboard': 'dashboard.html',
            'grades': 'grades.html',
            'material-tree': 'material-tree.html',
            'schedule': 'schedule.html',
            'registration': 'subject-registration.html',
            'community': 'student-community.html', 
            'logout': 'student-login.html'          
        };

        if (page === 'logout') {
            if (window.CampusAuth) {
                CampusAuth.clearSession();
            }
            window.location.href = 'student-login.html';
            return;
        }

        if (routes[page]) {
            window.location.href = routes[page];
        } else {
            console.warn(`Route not found for: ${page}`);
        }
    });
});