const CampusNav = {
    routes: {
        admin: {
            dashboard: 'dashboard.html',
            instructor: 'dashboard.html',
            student: 'dashboard.html',
            subjects: 'dashboard.html',
            community: 'community.html'
        },
        instructor: {
            instructor: 'quizzes-list.html',
            student: 'quizzes-list.html',
            subjects: 'quizzes-list.html',
            community: 'community-info.html'
        },
        student: {
            information: 'books-list.html',
            grades: 'quizzes-list.html',
            'material tree': 'material-tree.html',
            schedule: 'schedule.html',
            'subject registration': 'subject-registration.html'
        }
    },

    pageAliases: {
        admin: {
            'dashboard.html': 'dashboard',
            'community.html': 'community',
            'community-info.html': 'community'
        },
        instructor: {
            'quizzes-list.html': 'subjects',
            'quiz-per-subject.html': 'subjects',
            'community-info.html': 'community',
            'sheets-list.html': 'subjects',
            'assignments.html': 'subjects'
        },
        student: {
            'books-list.html': 'information',
            'sheets-list.html': 'information',
            'quizzes-list.html': 'grades',
            'material-tree.html': 'material tree',
            'schedule.html': 'schedule',
            'subject-registration.html': 'subject registration',
            'upload sheet.html': 'information'
        }
    },

    initSidebar() {
        const role = CampusUtils.getRoleFromPath();
        if (!role) return;

        const routeMap = this.routes[role];
        const currentPage = CampusUtils.getCurrentPageName();
        const activeLabel = this.pageAliases[role]?.[currentPage];

        document.querySelectorAll('aside nav a').forEach((link) => {
            const label = CampusUtils.getLinkLabel(link);
            const destination = routeMap[label];

            if (destination) {
                link.setAttribute('href', destination);
            }

            if (activeLabel && label === activeLabel) {
                link.classList.add('active');
            }

            if (label === 'logout') {
                
            };

            link.addEventListener('click', (event) => {
                if (!destination) {
                    event.preventDefault();
                }
            });
        });
    },

    initHeaderSearch() {
        const main = document.querySelector('main');
        if (!main) return;

        const headerSearch = main.querySelector('header input[type="search"], header input[name="searchValue"]');
        if (!headerSearch) return;

        headerSearch.addEventListener('input', CampusUtils.debounce((event) => {
            const query = CampusUtils.normalizeText(event.target.value);
            const searchableBlocks = main.querySelectorAll('.card, .cardBg, .material-card, .chat, .course-card, tbody tr, .info');
            searchableBlocks.forEach((block) => {
                if (block.closest('header')) return;
                const text = CampusUtils.normalizeText(block.textContent);
                block.style.display = !query || text.includes(query) ? '' : 'none';
            });
        }));
    },

    init() {
        this.initSidebar();
        this.initHeaderSearch();
    }
};

document.addEventListener('DOMContentLoaded', () => {
    if (!CampusAuth.isLoginPage()) {
        CampusNav.init();
    }
});

window.CampusNav = CampusNav;
