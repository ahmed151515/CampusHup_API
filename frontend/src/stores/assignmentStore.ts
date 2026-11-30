import { defineStore } from 'pinia'
import type { CourseFaculty, Assignment, Submission } from '../api/model'

interface AssignmentStoreState {
  courseFaculty: {
    items: Record<number, CourseFaculty>
    list: number[]
    loading: boolean
    error: string | null
    currentCourseCode: string | null
  }
  assignments: {
    items: Record<number, Assignment>
    list: number[]
    loading: boolean
    error: string | null
    currentCourseCode: string | null
  }
  submissions: {
    items: Submission[]
    loading: boolean
    error: string | null
    currentAssignmentId: number | null
  }
}

export const useAssignmentStore = defineStore('assignment', {
  state: (): AssignmentStoreState => ({
    courseFaculty: {
      items: {},
      list: [],
      loading: false,
      error: null,
      currentCourseCode: null
    },
    assignments: {
      items: {},
      list: [],
      loading: false,
      error: null,
      currentCourseCode: null
    },
    submissions: {
      items: [],
      loading: false,
      error: null,
      currentAssignmentId: null
    }
  }),
  actions: {
    setCourseFaculty(courseCode: string, facultyList: CourseFaculty[]) {
      this.courseFaculty.currentCourseCode = courseCode
      this.courseFaculty.items = {}
      this.courseFaculty.list = []
      facultyList.forEach((cf) => {
        if (cf.id !== undefined) {
          this.courseFaculty.items[cf.id] = cf
          this.courseFaculty.list.push(cf.id)
        }
      })
    },
    addCourseFaculty(cf: CourseFaculty) {
      if (cf.id !== undefined) {
        this.courseFaculty.items[cf.id] = cf
        if (!this.courseFaculty.list.includes(cf.id)) {
          this.courseFaculty.list.push(cf.id)
        }
      }
    },
    deactivateCourseFaculty(id: number) {
      if (this.courseFaculty.items[id]) {
        this.courseFaculty.items[id].is_active = false
      }
    },
    setAssignments(courseCode: string, assignmentsList: Assignment[]) {
      this.assignments.currentCourseCode = courseCode
      this.assignments.items = {}
      this.assignments.list = []
      assignmentsList.forEach((assignment) => {
        if (assignment.id !== undefined) {
          this.assignments.items[assignment.id] = assignment
          this.assignments.list.push(assignment.id)
        }
      })
    },
    addAssignment(assignment: Assignment) {
      if (assignment.id !== undefined) {
        this.assignments.items[assignment.id] = assignment
        if (!this.assignments.list.includes(assignment.id)) {
          this.assignments.list.push(assignment.id)
        }
      }
    },
    updateAssignment(assignment: Assignment) {
      if (assignment.id !== undefined && this.assignments.items[assignment.id]) {
        this.assignments.items[assignment.id] = assignment
      }
    },
    removeAssignment(id: number) {
      delete this.assignments.items[id]
      this.assignments.list = this.assignments.list.filter((x) => x !== id)
    },
    setSubmissions(assignmentId: number, submissionsList: Submission[]) {
      this.submissions.currentAssignmentId = assignmentId
      this.submissions.items = submissionsList
    }
  }
})
