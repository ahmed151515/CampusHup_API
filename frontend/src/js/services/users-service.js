/**
 * User accounts (admin / instructor / student).
 * API-ready: replace method bodies with HTTP calls later; keep return shapes stable.
 */
const UsersService = (function () {
    const ROLES = ['admin', 'instructor', 'student'];

    function generateId(role) {
        return `${role}-${Date.now()}-${Math.floor(Math.random() * 1000)}`;
    }

    function normalizeUsername(value) {
        return String(value || '').trim().toLowerCase();
    }

    function getFullName(user) {
        const first = user.firstName || user.profile?.firstName || '';
        const last = user.lastName || user.profile?.lastName || '';
        return `${first} ${last}`.trim() || user.username || 'User';
    }

    function flattenLegacy(record, role) {
        return {
            id: record.id || generateId(role),
            role,
            username: record.username || record.email || '',
            password: record.password || '',
            email: record.email || '',
            firstName: record.firstName || '',
            lastName: record.lastName || '',
            major: record.major || '',
            phone: record.phone || '',
            address: record.address || '',
            dob: record.dob || '',
            gender: record.gender || '',
            instImg: record.instImg || '',
            createdAt: record.createdAt || new Date().toISOString()
        };
    }

    function toLegacyStudent(user) {
        return {
            id: user.id,
            firstName: user.firstName,
            lastName: user.lastName,
            username: user.username,
            password: user.password,
            email: user.email,
            phone: user.phone,
            address: user.address,
            dob: user.dob,
            gender: user.gender,
            instImg: user.instImg
        };
    }

    function toLegacyInstructor(user) {
        return {
            id: user.id,
            firstName: user.firstName,
            lastName: user.lastName,
            major: user.major,
            phone: user.phone,
            address: user.address,
            email: user.email,
            username: user.username,
            password: user.password,
            instImg: user.instImg
        };
    }

    function syncLegacyStores(users) {
        const students = users.filter(u => u.role === 'student').map(toLegacyStudent);
        const instructors = users.filter(u => u.role === 'instructor').map(toLegacyInstructor);
        CampusStorage.set(STORAGE_KEYS.LEGACY_STUDENTS, students);
        CampusStorage.set(STORAGE_KEYS.LEGACY_INSTRUCTORS, instructors);
    }

    function getAll() {
        const list = CampusStorage.get(STORAGE_KEYS.USERS, []);
        return Array.isArray(list) ? list : [];
    }

    function saveAll(users) {
        CampusStorage.set(STORAGE_KEYS.USERS, users);
        syncLegacyStores(users);
        return users;
    }

    function getByRole(role) {
        return getAll().filter(u => u.role === role);
    }

    function findByUsername(username, role = null) {
        const key = normalizeUsername(username);
        if (!key) return null;
        return getAll().find(u => {
            if (normalizeUsername(u.username) !== key) return false;
            return !role || u.role === role;
        }) || null;
    }

    function findById(id) {
        return getAll().find(u => u.id === id) || null;
    }

    function validateAccountPayload(payload, { isUpdate = false, existingId = null } = {}) {
        const errors = [];
        const username = (payload.username || '').trim();
        const password = payload.password || '';

        if (!username) {
            errors.push('Username is required.');
        } else if (username.length < 3) {
            errors.push('Username must be at least 3 characters.');
        }

        if (!isUpdate || password) {
            if (!password) {
                errors.push('Password is required.');
            } else if (password.length < 8 || password.length > 15) {
                errors.push('Password must be between 8 and 15 characters.');
            }
        }

        if (!payload.role || !ROLES.includes(payload.role)) {
            errors.push('Invalid account role.');
        }

        const duplicate = findByUsername(username, payload.role);
        if (duplicate && duplicate.id !== existingId) {
            errors.push('An account with this username already exists for this role.');
        }

        if (payload.role === 'instructor' && !isUpdate) {
            if (!(payload.firstName || '').trim()) errors.push('First name is required.');
            if (!(payload.phone || '').trim()) errors.push('Phone number is required.');
        }

        if (payload.role === 'student' && !isUpdate) {
            if (!(payload.firstName || '').trim()) errors.push('First name is required.');
        }

        return errors;
    }

function create(payload) {
        const errors = validateAccountPayload(payload);
        if (errors.length) {
            return { ok: false, errors };
        }

        const user = {
            id: generateId(payload.role),
            role: payload.role,
            username: payload.username.trim(),
            password: payload.password,
            email: (payload.email || '').trim(),
            firstName: (payload.firstName || '').trim(),
            lastName: (payload.lastName || '').trim(),
            major: (payload.major || '').trim(),
            phone: (payload.phone || '').trim(),
            address: (payload.address || '').trim(),
            dob: (payload.dob || '').trim(),
            gender: (payload.gender || '').trim(),
            instImg: payload.instImg || '',
            createdAt: new Date().toISOString(),
            
            studentId: (payload.studentId || '').trim(),
            academicYear: payload.academicYear || '',
            fatherName: (payload.fatherName || '').trim(),
            motherName: (payload.motherName || '').trim(),
            fatherPhone: (payload.fatherPhone || '').trim(),
            motherPhone: (payload.motherPhone || '').trim(),
            subjects: payload.subjects || []
        };

        const users = getAll();
        users.push(user);
        saveAll(users);
        return { ok: true, user };
    }

    function update(id, updates) {
        const users = getAll();
        const index = users.findIndex(u => u.id === id);
        if (index === -1) {
            return { ok: false, errors: ['User not found.'] };
        }

        const merged = { ...users[index], ...updates };
        if (updates.username !== undefined) merged.username = updates.username.trim();
        const errors = validateAccountPayload(merged, {
            isUpdate: true,
            existingId: id
        });
        if (errors.length) {
            return { ok: false, errors };
        }

        if (updates.password) {
            merged.password = updates.password;
        }

        users[index] = merged;
        saveAll(users);
        return { ok: true, user: merged };
    }

    function remove(id) {
        const users = getAll().filter(u => u.id !== id);
        saveAll(users);
        return { ok: true };
    }

    function removeByName(role, fullName) {
        const users = getAll();
        const target = users.find(u => u.role === role && getFullName(u) === fullName.trim());
        if (!target) return { ok: false, errors: ['User not found.'] };
        return remove(target.id);
    }

    function authenticate(username, password, role) {
        const user = findByUsername(username, role);
        if (!user) {
            return { ok: false, errors: ['Invalid username or password.'] };
        }
        if (user.password !== password) {
            return { ok: false, errors: ['Invalid username or password.'] };
        }
        return {
            ok: true,
            user: {
                id: user.id,
                role: user.role,
                username: user.username,
                displayName: getFullName(user)
            }
        };
    }

    function upsertFromLegacy() {
        if (CampusStorage.get(STORAGE_KEYS.MIGRATED)) {
            return getAll();
        }

        const users = getAll();
        const existingIds = new Set(users.map(u => u.id));

        const legacyStudents = CampusStorage.get(STORAGE_KEYS.LEGACY_STUDENTS, []) || [];
        legacyStudents.forEach(record => {
            const flat = flattenLegacy(record, 'student');
            if (!flat.username) flat.username = `student${flat.id}`.slice(0, 20);
            if (!flat.password) flat.password = 'Student123';
            if (!existingIds.has(flat.id) && !findByUsername(flat.username, 'student')) {
                users.push(flat);
                existingIds.add(flat.id);
            }
        });

        const legacyInstructors = CampusStorage.get(STORAGE_KEYS.LEGACY_INSTRUCTORS, []) || [];
        legacyInstructors.forEach(record => {
            const flat = flattenLegacy(record, 'instructor');
            if (!flat.username) {
                const base = (flat.firstName || 'instructor').toLowerCase().replace(/\s+/g, '');
                flat.username = base || `instructor${flat.id}`;
            }
            if (!flat.password) flat.password = 'Instruct1';
            if (!existingIds.has(flat.id) && !findByUsername(flat.username, 'instructor')) {
                users.push(flat);
                existingIds.add(flat.id);
            }
        });

        saveAll(users);
        CampusStorage.set(STORAGE_KEYS.MIGRATED, true);
        return users;
    }

    function ensureDefaultAdmin() {
        const admins = getByRole('admin');
        if (admins.length) return admins[0];

        const admin = {
            id: generateId('admin'),
            role: 'admin',
            username: 'admin',
            password: 'admin12345',
            firstName: 'Campus',
            lastName: 'Admin',
            email: 'admin@campushub.local',
            createdAt: new Date().toISOString()
        };
        const users = getAll();
        users.push(admin);
        saveAll(users);
        return admin;
    }

    return {
        ROLES,
        getAll,
        getByRole,
        findByUsername,
        findById,
        getFullName,
        create,
        update,
        remove,
        removeByName,
        authenticate,
        validateAccountPayload,
        upsertFromLegacy,
        ensureDefaultAdmin,
        syncLegacyStores,
        saveAll
    };
})();

window.UsersService = UsersService;
