import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { Course, Material, QuizList, QuizCreateUpdate, QuestionWrite } from '../api/model'

export const useFacultyStore = defineStore('faculty', () => {
  const activeCourseCode = ref<string | null>(null)
  const activeCourse = ref<Course | null>(null)
  const materials = ref<Material[]>([])
  const quizzes = ref<QuizList[]>([])

  // Quiz Draft Builder State
  const quizDraft = ref<QuizCreateUpdate>({
    id: 0,
    title: '',
    description: '',
    duration_minutes: 30,
    questions: []
  })

  function setActiveCourseCode(code: string | null) {
    activeCourseCode.value = code
  }

  function setActiveCourse(course: Course | null) {
    activeCourse.value = course
    if (course) {
      activeCourseCode.value = course.course_code
    }
  }

  function setMaterials(items: Material[]) {
    materials.value = items
  }

  function setQuizzes(items: QuizList[]) {
    quizzes.value = items
  }

  function initQuizDraft(initial?: Partial<QuizCreateUpdate>) {
    quizDraft.value = {
      id: initial?.id ?? 0,
      title: initial?.title ?? '',
      description: initial?.description ?? '',
      duration_minutes: initial?.duration_minutes ?? 30,
      questions: initial?.questions ? JSON.parse(JSON.stringify(initial.questions)) : []
    }
  }

  function addQuestion(type: 'mcq' | 'essay') {
    const nextOrder = quizDraft.value.questions.length
    const newQuestion: QuestionWrite = {
      id: 0,
      text: '',
      order: nextOrder,
      marks: type === 'mcq' ? 2 : 5,
      question_type: type,
      choice_1: type === 'mcq' ? '' : undefined,
      choice_2: type === 'mcq' ? '' : undefined,
      choice_3: type === 'mcq' ? '' : undefined,
      choice_4: type === 'mcq' ? '' : undefined,
      correct_choice: type === 'mcq' ? 1 : null
    }
    quizDraft.value.questions.push(newQuestion)
  }

  function removeQuestion(index: number) {
    quizDraft.value.questions.splice(index, 1)
    // Re-index orders sequentially
    quizDraft.value.questions.forEach((q, idx) => {
      q.order = idx
    })
  }

  function moveQuestion(index: number, direction: 'up' | 'down') {
    const targetIdx = direction === 'up' ? index - 1 : index + 1
    if (targetIdx < 0 || targetIdx >= quizDraft.value.questions.length) return
    const temp = quizDraft.value.questions[index]
    quizDraft.value.questions[index] = quizDraft.value.questions[targetIdx]
    quizDraft.value.questions[targetIdx] = temp
    // Re-index orders
    quizDraft.value.questions.forEach((q, idx) => {
      q.order = idx
    })
  }

  function resetQuizDraft() {
    quizDraft.value = {
      id: 0,
      title: '',
      description: '',
      duration_minutes: 30,
      questions: []
    }
  }

  return {
    activeCourseCode,
    activeCourse,
    materials,
    quizzes,
    quizDraft,
    setActiveCourseCode,
    setActiveCourse,
    setMaterials,
    setQuizzes,
    initQuizDraft,
    addQuestion,
    removeQuestion,
    moveQuestion,
    resetQuizDraft
  }
})
