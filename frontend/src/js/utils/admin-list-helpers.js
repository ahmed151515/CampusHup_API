/**
 * Shared helpers for admin student/instructor list pages.
 */
const AdminListHelpers = {
    async ensureServices() {
        if (window.UsersService) return true;
        if (window.loadCampusServices) {
            try {
                await window.loadCampusServices();
            } catch (e) {
                console.warn('Campus services failed to load', e);
            }
        }
        return Boolean(window.UsersService);
    },

    bindAddNew(targetUrl) {
        const navigate = (event) => {
            event.preventDefault();
            event.stopPropagation();
            window.location.href = targetUrl;
        };

        document.getElementById('addBtn')?.addEventListener('click', navigate);
        document.querySelector('.add_button .add_new')?.addEventListener('click', navigate);
    },

    getUsers(role) {
        if (window.UsersService) {
            return UsersService.getByRole(role);
        }
        const key = role === 'instructor' ? 'allInstructors' : 'allStudents';
        if (window.CampusHub) {
            return CampusHub.getStorage(key, []);
        }
        try {
            return JSON.parse(localStorage.getItem(key) || '[]');
        } catch {
            return [];
        }
    },

    saveUsers(role, list) {
        if (window.UsersService) {
            const others = UsersService.getAll().filter(u => u.role !== role);
            const mapped = list.map(item => ({
                ...item,
                role,
                id: item.id || `${role}-${Date.now()}-${Math.floor(Math.random() * 1000)}`
            }));
            UsersService.saveAll(others.concat(mapped));
            return;
        }

        const key = role === 'instructor' ? 'allInstructors' : 'allStudents';
        if (window.CampusHub) {
            CampusHub.setStorage(key, list);
        } else {
            localStorage.setItem(key, JSON.stringify(list));
        }
    }
};

window.AdminListHelpers = AdminListHelpers;
