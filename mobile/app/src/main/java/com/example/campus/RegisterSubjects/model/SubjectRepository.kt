package com.example.campus.RegisterSubjects.model


object SubjectRepository {

    private val firstSemesterSubjects = mutableListOf(
        Subject(1, "Image Processing", "CS213", 3, SubjectStatus.MANDATORY, Semester.FIRST, true),
        Subject(2, "Information Security", "CS213", 3, SubjectStatus.OPTIONAL, Semester.FIRST, true),
        Subject(3, "Data Structure", "CS213", 3, SubjectStatus.LOCKED, Semester.FIRST, false),
        Subject(4, "Compiler Design", "CS213", 3, SubjectStatus.OPTIONAL, Semester.FIRST, true),
        Subject(5, "Distributed System", "CS213", 3, SubjectStatus.OPTIONAL, Semester.FIRST, true),
        Subject(6, "Operating Systems", "CS214", 3, SubjectStatus.MANDATORY, Semester.FIRST, false),
        Subject(7, "Computer Networks", "CS215", 3, SubjectStatus.OPTIONAL, Semester.FIRST, false),
        Subject(8, "Software Engineering", "CS216", 3, SubjectStatus.LOCKED, Semester.FIRST, false)
    )

    private val secondSemesterSubjects = mutableListOf(
        Subject(9, "Machine Learning", "CS301", 3, SubjectStatus.MANDATORY, Semester.SECOND),
        Subject(10, "Database Systems", "CS302", 3, SubjectStatus.OPTIONAL, Semester.SECOND),
        Subject(11, "Computer Vision", "CS303", 3, SubjectStatus.LOCKED, Semester.SECOND),
        Subject(12, "Artificial Intelligence", "CS304", 3, SubjectStatus.OPTIONAL, Semester.SECOND),
        Subject(13, "Web Development", "CS305", 3, SubjectStatus.MANDATORY, Semester.SECOND),
        Subject(14, "Mobile Computing", "CS306", 3, SubjectStatus.LOCKED, Semester.SECOND)
    )

    private val summerSubjects = mutableListOf(
        Subject(15, "Internship Project", "CS401", 6, SubjectStatus.MANDATORY, Semester.SUMMER),
        Subject(16, "Research Methods", "CS402", 3, SubjectStatus.OPTIONAL, Semester.SUMMER),
        Subject(17, "Technical Writing", "CS403", 3, SubjectStatus.LOCKED, Semester.SUMMER),
        Subject(18, "Cloud Computing", "CS404", 3, SubjectStatus.OPTIONAL, Semester.SUMMER)
    )

    fun getSubjectsForSemester(
        semester: Semester
    ): MutableList<Subject> {
        return when (semester) {
            Semester.FIRST -> firstSemesterSubjects
            Semester.SECOND -> secondSemesterSubjects
            Semester.SUMMER -> summerSubjects
        }
    }

    fun getRegisteredSubjectsForSemester(
        semester: Semester
    ): List<Subject> {
        return getSubjectsForSemester(semester)
            .filter { it.isSelected }
    }
}