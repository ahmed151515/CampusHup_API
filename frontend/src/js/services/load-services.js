/**
 * Loads service modules in dependency order (for pages without a bundler).
 */
(function () {
    const SERVICE_SCRIPTS = [
        'storage-keys.js',
        'storage.js',
        'users-service.js',
        'auth-service.js',
        'quizzes-service.js',
        'submissions-service.js',
        'bootstrap.js'
    ];

    function scriptBase() {
        const current = document.currentScript;
        if (current?.src) {
            return current.src.replace(/[^/]+$/, '');
        }
        return '../../js/services/';
    }

    function loadScript(src) {
        return new Promise((resolve, reject) => {
            const existing = document.querySelector(`script[src="${src}"]`);
            if (existing) {
                if (existing.dataset.loaded === 'true') {
                    resolve();
                    return;
                }
                existing.addEventListener('load', () => resolve());
                existing.addEventListener('error', reject);
                return;
            }
            const el = document.createElement('script');
            el.src = src;
            el.async = false;
            el.dataset.loaded = 'false';
            el.onload = () => {
                el.dataset.loaded = 'true';
                resolve();
            };
            el.onerror = reject;
            document.head.appendChild(el);
        });
    }

    async function loadCampusServices() {
        if (window.CampusServicesReady) {
            return window.CampusServicesReady;
        }

        const base = scriptBase();
        window.CampusServicesReady = (async () => {
            for (const file of SERVICE_SCRIPTS) {
                await loadScript(base + file);
            }
            if (window.CampusBootstrap) {
                CampusBootstrap.init();
            }
        })();

        return window.CampusServicesReady;
    }

    window.loadCampusServices = loadCampusServices;
    loadCampusServices();
})();
