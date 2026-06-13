/**
 * Central localStorage keys — swap implementation later without touching UI modules.
 */
const STORAGE_KEYS = {
    USERS: 'campusHub_users',
    MIGRATED: 'campusHub_dataMigrated',
    SESSION: 'campusHubSession',
    BOOKS: 'instructorBooks',
    SHEETS: 'instructorSheets',
    QUIZZES: 'campusHub_quizzes',
    VIEW_INSTRUCTOR: 'instructorViewDocument',
    VIEW_STUDENT: 'studentViewDocument',
    QUIZ_ATTEMPTS: 'quizAttempts',
    QUIZ_ATTEMPTS_LEGACY: 'studentQuizAttempts',
    SHEET_SUBMISSIONS: 'sheetSubmissions',
    LEGACY_STUDENTS: 'allStudents',
    LEGACY_INSTRUCTORS: 'allInstructors',
    LEGACY_SUBJECTS: 'allSubjects'
};

window.STORAGE_KEYS = STORAGE_KEYS;
