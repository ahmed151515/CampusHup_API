/**
 * Thin persistence layer — replace with fetch()/API client when backend is ready.
 */
const CampusStorage = {
    get(key, fallback = null) {
        try {
            const raw = localStorage.getItem(key);
            if (raw === null || raw === undefined) return fallback;
            return JSON.parse(raw);
        } catch {
            return fallback;
        }
    },

    set(key, value) {
        localStorage.setItem(key, JSON.stringify(value));
        return value;
    },

    remove(key) {
        localStorage.removeItem(key);
    },

    has(key) {
        return localStorage.getItem(key) !== null;
    }
};

window.CampusStorage = CampusStorage;
