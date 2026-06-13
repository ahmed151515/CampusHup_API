/**
 * Shared student session + registered-course access helpers.
 */
const StudentAccess = (function () {
    function getCurrentStudent() {
        const session = window.CampusAuth?.getSession?.() || null;
        const allUsers = window.UsersService
            ? UsersService.getAll()
            : JSON.parse(localStorage.getItem('campusHub_users') || '[]');

        let user = null;

        const storedStudent = localStorage.getItem('currentLoggedInStudent');
        if (storedStudent) {
            try {
                const parsed = JSON.parse(storedStudent);
                user = allUsers.find(u => u.id === parsed.id) || parsed;
            } catch {
                user = null;
            }
        }

        if (!user && session?.userId) {
            user = allUsers.find(u => u.id === session.userId) || null;
        }

        if (!user) {
            const username = localStorage.getItem('currentUser');
            if (username) {
                user = allUsers.find(u => u.username === username && u.role === 'student') || null;
            }
        }

        return user;
    }

    function getRegisteredCourses(student) {
        const user = student || getCurrentStudent();
        if (!user) return [];
        return user.registeredCourses || user.subjects || [];
    }

    function getCourseId(item) {
        if (!item) return '';
        return String(item.courseId || item.subject || item.subjectTitle || '').trim();
    }

    function isRegisteredInCourse(courseId, student) {
        const courses = getRegisteredCourses(student);
        if (!courses.length) return false;
        const key = String(courseId || '').trim().toLowerCase();
        if (!key) return false;
        return courses.some(c => String(c).trim().toLowerCase() === key);
    }

    function filterByRegisteredCourses(items, student) {
        const courses = getRegisteredCourses(student);
        if (!courses.length) return [];
        return (items || []).filter(item => isRegisteredInCourse(getCourseId(item), student));
    }

    function requireStudent() {
        const student = getCurrentStudent();
        if (!student || student.role !== 'student') {
            alert('Please log in as a student to access this content.');
            window.location.href = 'student-login.html';
            return null;
        }
        return student;
    }

    function requireCourseAccess(courseId, redirectTo) {
        const student = requireStudent();
        if (!student) return false;
        if (!isRegisteredInCourse(courseId, student)) {
            alert('You are not registered in this course. This material is not available to you.');
            window.location.href = redirectTo || 'material-tree.html';
            return false;
        }
        return true;
    }

    function getStudentFullName(student) {
        const user = student || getCurrentStudent();
        if (!user) return 'Student';
        if (window.UsersService) {
            return UsersService.getFullName(user);
        }
        return `${user.firstName || ''} ${user.lastName || ''}`.trim() || user.username || 'Student';
    }

    function getStudentId(student) {
        const user = student || getCurrentStudent();
        return user?.studentId || user?.id || '';
    }

    return {
        getCurrentStudent,
        getRegisteredCourses,
        getCourseId,
        isRegisteredInCourse,
        filterByRegisteredCourses,
        requireStudent,
        requireCourseAccess,
        getStudentFullName,
        getStudentId
    };
})();

window.StudentAccess = StudentAccess;
