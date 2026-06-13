document.addEventListener('DOMContentLoaded', () => {
    const start = () => {
        window.initCampusHubStudentNavigation();

        if (window.location.pathname.includes('student-info')) {
            const loadDashboard = () => {
                if (document.querySelector('script[src*="dashboard.js"]')) return;
                const dash = document.createElement('script');
                dash.src = '../../js/modules/shared/dashboard.js';
                document.body.appendChild(dash);
            };
            if (window.CampusHub) loadDashboard();
            else {
                const hub = document.createElement('script');
                hub.src = '../../js/utils/campus-hub.js';
                hub.onload = loadDashboard;
                document.head.appendChild(hub);
            }
        }
    };

    if (typeof window.initCampusHubStudentNavigation === 'function') {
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
