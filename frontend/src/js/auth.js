const CampusAuth = {
    storageKey: 'campusHubSession',
    apiBase: 'https://campus-hup-api--ahmedarafa20044.replit.app',

    getLoginPath() {
        return '/admin-login.html';
    },

    getDefaultLanding(role) {
        const pages = {
            admin: '../admin/dashboard.html',
            lecturer: '../instructor/dashboard.html',
            student: '../student/dashboard.html'
        };
        return pages[role] || '../student/material-tree.html';
    },

    getSession() {
        const raw = sessionStorage.getItem(this.storageKey) || localStorage.getItem(this.storageKey);
        if (!raw) return null;

        try {
            return JSON.parse(raw);
        } catch (e) {
            return null;
        }
    },

    setSession(session, remember) {
        const payload = JSON.stringify(session);

        sessionStorage.setItem(this.storageKey, payload);

        if (remember) {
            localStorage.setItem(this.storageKey, payload);
        } else {
            localStorage.removeItem(this.storageKey);
        }
    },

    async authorizedFetch(url, options = {}) {
        let session = this.getSession();

        if (!session) {
            this.logout();
            return;
        }

        options.headers = {
            ...options.headers,
            Authorization: `Bearer ${session.accessToken}`,
            'Content-Type': 'application/json'
        };

        try {
            let response = await fetch(`${this.apiBase}${url}`, options);

            if (response.status === 401) {
                const refreshResponse = await fetch(`${this.apiBase}/api/v1/auth/token/refresh/`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        refresh: session.refreshToken
                    })
                });

                if (refreshResponse.ok) {
                    const newTokens = await refreshResponse.json();

                    session.accessToken = newTokens.access;

                    this.setSession(
                        session,
                        !!localStorage.getItem(this.storageKey)
                    );

                    options.headers.Authorization = `Bearer ${newTokens.access}`;

                    return await fetch(`${this.apiBase}${url}`, options);
                } else {
                    this.logout();
                }
            }

            return response;

        } catch (error) {
            console.error('Network or Server error:', error);
            throw error;
        }
    },

    async logout() {
        const session = this.getSession();

        if (session && session.refreshToken) {
            try {
                await fetch(`${this.apiBase}/api/v1/auth/logout/`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        refresh: session.refreshToken
                    })
                });
            } catch (e) {
                console.error('Logout API error:', e);
            }
        }

        sessionStorage.clear();
        localStorage.removeItem(this.storageKey);
        localStorage.removeItem('currentLoggedInInstructor');
        localStorage.removeItem('currentUser');
        localStorage.removeItem('currentLoggedInStudent');

        window.location.href =
            window.location.origin + this.getLoginPath();
    },

    async login(collegeId, password, remember) {
        const response = await fetch(`${this.apiBase}/api/v1/auth/login/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                college_id: collegeId,
                password: password
            })
        });

        if (!response.ok) {
            throw new Error('Login failed');
        }

        const data = await response.json();

        const profileResponse = await fetch(
            `${this.apiBase}/api/v1/accounts/me/`,
            {
                headers: {
                    Authorization: `Bearer ${data.access}`
                }
            }
        );

        if (!profileResponse.ok) {
            throw new Error('Failed to load profile');
        }

        const profile = await profileResponse.json();

        let role = 'admin';

        if (profile.student_profile) {
            role = 'student';
        } else if (profile.faculty_profile) {
            role = 'lecturer';   
        }

        const session = {
            loggedIn: true,
            accessToken: data.access,
            refreshToken: data.refresh,
            role: role,
            user: profile
        };

        this.setSession(session, remember);

        return session;
    },

    initLoginForm() {
        const form = document.querySelector('form');
        const loader = document.getElementById('login-loader');

        if (!form) return;

        form.addEventListener('submit', async (event) => {
            event.preventDefault();

            if (loader) loader.classList.remove('loader-hidden');

            const collegeId = document
                .getElementById('InputuserName')
                ?.value.trim();

            const password =
                document.getElementById('Inputpassword')?.value;

            const remember =
                document.getElementById('Inputcheckbox')?.checked;

            try {
                const session = await this.login(
                    collegeId,
                    password,
                    remember
                );

                window.location.href =
                    this.getDefaultLanding(session.role);

            } catch (e) {
                if (loader) loader.classList.add('loader-hidden');

                window.alert('Login failed. Please check your credentials.');
            }
        });
    },

    requireAuth() {
        if (this.isLoginPage()) return;

        const session = this.getSession();

        if (!session || !session.loggedIn) {
            window.location.href =
                window.location.origin + this.getLoginPath();
        }
    },

    isLoginPage() {
        return /admin-login\.html$/i.test(window.location.pathname);
    },

    init() {
        if (this.isLoginPage()) {
            this.initLoginForm();
        } else {
            this.requireAuth();
        }
    }
};

document.addEventListener('DOMContentLoaded', () => {
    CampusAuth.init();
});

window.CampusAuth = CampusAuth;