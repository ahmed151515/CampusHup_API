(function () {
    const LOGOUT_HREF = '../../../index.html';

    function getSidebarLabel(item) {
        const label = item.querySelector('p');
        return (label ? label.textContent : item.textContent).trim().toLowerCase();
    }

    function getCurrentPage() {
        return window.location.pathname.split('/').pop() || '';
    }

    function setActiveSidebarItem(item) {
        const sideBarItems = document.querySelectorAll('.sideBar-item');
        sideBarItems.forEach(el => {
            el.classList.remove('active');
            el.removeAttribute('id');
        });
        item.classList.add('active');
        item.setAttribute('id', 'blue-sideBar');
    }

    function navigateTo(href, clickedItem) {
        if (!href) return;
        const current = getCurrentPage();
        if (current === href) return;
        if (clickedItem) setActiveSidebarItem(clickedItem);
        window.location.href = href;
    }

    function bindSidebarRoutes(routeList, options) {
        const sidebar = document.querySelector('.sideBar');
        if (!sidebar) return;

        const boundKey = options.boundKey || 'navBound';
        if (sidebar.dataset[boundKey] === 'true') return;
        sidebar.dataset[boundKey] = 'true';

        const sideBarItems = sidebar.querySelectorAll('.sideBar-item');

        sideBarItems.forEach(item => {
            item.addEventListener('click', function () {
                const label = getSidebarLabel(this);

                if (label.includes('logout')) {
                    if (confirm('Are you sure you want to logout?')) {
                        window.location.href = "../../pages/admin/admin-login.html";
                    }
                    return;
                }
                if (label.includes('dashboard')) {
                    window.location.href = "../../pages/instructor/dashboard.html";
                }
                if (label.includes('student')) {
                    window.location.href = "../../pages/instructor/students-list.html";
                }

                if (label.includes('community')) {
                    window.location.href = "../../pages/instructor/community.html";
                   
                } return;

                for (const route of routeList) {
                    if (!route.match(label)) continue;

                    if (route.action === 'logout') {
                        if (confirm('Are you sure you want to logout?')) {
                            window.location.href = 'src/pages/admin/admin-login.html';
                        }
                        return;
                    }

                    if (route.action === 'community') {
                        window.location.href = "../../pages/instructor/community.html";
                    }

                    return;
                }
            });
        });
    }

    const INSTRUCTOR_ROUTES = [
        { match: l => l.includes('subject registration'), href: 'subject-list.html' },
        { match: l => l.includes('material tree'), href: 'book-list.html' },
        { match: l => l.includes('subjects'), href: 'subject-list.html' },
        { match: l => l.includes('information'), href: 'dashboard.html' },
        { match: l => l.includes('instructor'), href: 'dashboard.html' },
        { match: l => l.includes('student'), href: 'students-list.html' },
        { match: l => l.includes('grades'), href: 'grades.html' }
    ];

    const STUDENT_ROUTES = [
        { match: l => l.includes('subject registration'), href: 'upload-sheet.html' },
        { match: l => l.includes('material tree'), href: 'sheets.html' },
        { match: l => l.includes('schedule'), href: 'quiz.html' },
        { match: l => l.includes('grades'), href: 'grades.html' },
        { match: l => l.includes('information'), href: 'student-info.html' }
    ];

    const STUDENT_MISLABEL_ROUTES = [
        { match: l => l.includes('subjects'), href: 'upload-sheet.html' },
        { match: l => l.includes('student'), href: 'grades.html' },
        { match: l => l.includes('instructor'), href: 'student-info.html' }
    ];

    function bindLogoNavigation(homeHref) {
        const logo = document.querySelector('.nav .logo') || document.querySelector('.sideBar .logo');
        if (!logo || logo.dataset.navBound === 'true') return;
        logo.dataset.navBound = 'true';
        logo.style.cursor = 'pointer';
        logo.addEventListener('click', () => {
            if (getCurrentPage() !== homeHref) {
                window.location.href = homeHref;
            }
        });
    }

    window.initCampusHubInstructorNavigation = function () {
        bindSidebarRoutes(INSTRUCTOR_ROUTES, { boundKey: 'instructorNavBound' });
        bindLogoNavigation('instructor-info(EDIT).html');
    };

    window.initCampusHubStudentNavigation = function () {
        bindSidebarRoutes(STUDENT_ROUTES, { boundKey: 'studentNavBound' });
        bindLogoNavigation('student-info.html');
    };

    window.initCampusHubStudentMislabeledSidebar = function () {
        bindSidebarRoutes(STUDENT_MISLABEL_ROUTES, { boundKey: 'studentMislabelNavBound' });
        bindLogoNavigation('student-info.html');
    };

    const ADMIN_ROUTES = [
        { match: l => l.includes('instructor'), href: 'instructors-list.html' },
        { match: l => l.includes('student'), href: 'students-list.html' },
        { match: l => l.includes('subjects'), href: 'subjects-list.html' },
        { match: l => l.includes('dashboard') || l.includes('home'), href: 'students-list.html' }
    ];

    window.initCampusHubAdminNavigation = function () {
        bindSidebarRoutes(ADMIN_ROUTES, { boundKey: 'adminNavBound' });
        bindLogoNavigation('students-list.html');
    };

    window.rewireInlineNavigationButtons = function (replacements) {
        document.querySelectorAll('button[onclick]').forEach(btn => {
            const onclick = btn.getAttribute('onclick') || '';
            replacements.forEach(({ pattern, href }) => {
                if (!pattern.test(onclick)) return;
                btn.removeAttribute('onclick');
                btn.addEventListener('click', (e) => {
                    e.preventDefault();
                    window.location.href = href;
                });
            });
        });
    };

    window.bindCardNavigation = function (cards, rules) {
        cards.forEach(card => {
            const text = card.textContent.toLowerCase();
            const rule = rules.find(r => r.match(text));
            if (!rule) return;
            card.style.cursor = 'pointer';
            card.addEventListener('click', () => {
                window.location.href = rule.href;
            });
        });
    };

    function loadNavigationScript() {
        return new Promise((resolve, reject) => {
            if (window.initCampusHubInstructorNavigation) {
                resolve();
                return;
            }
            const existing = document.querySelector('script[data-campus-nav]');
            if (existing) {
                existing.addEventListener('load', () => resolve());
                existing.addEventListener('error', reject);
                return;
            }
            const script = document.createElement('script');
            script.src = '../../js/utils/navigation.js';
            script.dataset.campusNav = 'true';
            script.onload = () => resolve();
            script.onerror = reject;
            document.head.appendChild(script);
        });
    }

    window.ensureCampusHubNavigation = loadNavigationScript;
})();

