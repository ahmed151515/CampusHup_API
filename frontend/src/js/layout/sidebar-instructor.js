function bootInstructorSidebarNavigation() {
    const path = window.location.pathname.replace(/\\/g, '/');

    if (path.includes('/pages/student/upload-sheet')) {
        window.initCampusHubStudentMislabeledSidebar();
        return;
    }

    if (!path.includes('/pages/student/')) {
        window.initCampusHubInstructorNavigation();
    }

    if (path.includes('instructor-info')) {
        const loadDashboard = () => {
            if (document.querySelector('script[src*="dashboard.js"]')) return;
            const script = document.createElement('script');
            script.src = '../../js/modules/shared/dashboard.js';
            document.body.appendChild(script);
        };

        if (window.CampusHub) {
            loadDashboard();
        } else {
            const hub = document.createElement('script');
            hub.src = '../../js/utils/campus-hub.js';
            hub.onload = loadDashboard;
            document.head.appendChild(hub);
        }
    }
}

document.addEventListener('DOMContentLoaded', () => {
    const start = () => {
        bootInstructorSidebarNavigation();
    };

    if (typeof window.initCampusHubInstructorNavigation === 'function') {
        start();
        return;
    }

    const existing = document.querySelector('script[data-campus-nav]');
    if (existing) {
        existing.addEventListener('load', start);
        return;
    }

    const script = document.createElement('script');
    script.src = '../../js/utils/navigation.js';
    script.dataset.campusNav = 'true';
    script.onload = start;
    document.head.appendChild(script);
});
