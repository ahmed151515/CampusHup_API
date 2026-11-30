<script setup lang="ts">
import type { QuestionWrite } from '../../api/model'

const props = defineProps<{
  question: QuestionWrite
  index: number
  totalCount: number
  readOnly?: boolean
}>()

const emit = defineEmits<{
  (e: 'remove', index: number): void
  (e: 'move-up', index: number): void
  (e: 'move-down', index: number): void
}>()

const changeType = (newType: 'mcq' | 'essay') => {
  if (props.readOnly) return
  props.question.question_type = newType
  if (newType === 'mcq') {
    if (!props.question.correct_choice) props.question.correct_choice = 1
  } else {
    props.question.correct_choice = null
    props.question.choice_1 = undefined
    props.question.choice_2 = undefined
    props.question.choice_3 = undefined
    props.question.choice_4 = undefined
  }
}
</script>

<template>
  <div class="question-editor-card" :class="{ 'is-readonly': readOnly }">
    <!-- Header -->
    <div class="card-top">
      <div class="top-left">
        <span class="question-number-badge">Q{{ index + 1 }}</span>
        
        <div class="type-toggle-group">
          <button 
            type="button"
            class="type-toggle-btn"
            :class="{ active: question.question_type === 'mcq' }"
            :disabled="readOnly"
            @click="changeType('mcq')"
          >
            Multiple Choice (MCQ)
          </button>
          <button 
            type="button"
            class="type-toggle-btn"
            :class="{ active: question.question_type === 'essay' }"
            :disabled="readOnly"
            @click="changeType('essay')"
          >
            Essay
          </button>
        </div>
      </div>

      <div class="top-right">
        <div class="marks-input-group">
          <label :for="`marks-${index}`" class="marks-label">Points:</label>
          <input 
            :id="`marks-${index}`"
            v-model.number="question.marks" 
            type="number" 
            min="1" 
            max="100"
            class="marks-input"
            :disabled="readOnly"
            required
          />
        </div>

        <div v-if="!readOnly" class="order-controls">
          <button 
            type="button"
            class="btn-control" 
            title="Move Question Up"
            :disabled="index === 0"
            @click="emit('move-up', index)"
          >
            &uarr;
          </button>
          <button 
            type="button"
            class="btn-control" 
            title="Move Question Down"
            :disabled="index === totalCount - 1"
            @click="emit('move-down', index)"
          >
            &darr;
          </button>
          <button 
            type="button"
            class="btn-control btn-delete" 
            title="Delete Question"
            @click="emit('remove', index)"
          >
            &times;
          </button>
        </div>
      </div>
    </div>

    <!-- Question Prompt Body -->
    <div class="prompt-group">
      <label :for="`prompt-${index}`" class="field-label">
        Question Statement / Prompt <span class="required">*</span>
      </label>
      <textarea 
        :id="`prompt-${index}`"
        v-model="question.text"
        rows="2"
        class="prompt-textarea"
        placeholder="Enter the problem statement or evaluation question..."
        :disabled="readOnly"
        required
      ></textarea>
    </div>

    <!-- MCQ Choices Section -->
    <div v-if="question.question_type === 'mcq'" class="choices-container">
      <div class="choices-heading">
        <span class="field-label">Choices & Correct Answer Selection <span class="required">*</span></span>
        <span class="choices-hint">Select the radio button next to the correct answer</span>
      </div>

      <div class="choices-list">
        <!-- Choice 1 -->
        <div class="choice-row" :class="{ 'is-correct': question.correct_choice === 1 }">
          <label class="radio-wrapper" :title="'Set Choice 1 as correct answer'">
            <input 
              v-model="question.correct_choice" 
              type="radio" 
              :name="`correct-choice-${index}`" 
              :value="1" 
              :disabled="readOnly"
            />
            <span class="choice-tag">1</span>
          </label>
          <input 
            v-model="question.choice_1"
            type="text" 
            class="choice-input" 
            placeholder="Option 1 text..." 
            :disabled="readOnly"
            maxlength="500"
            required
          />
          <span v-if="question.correct_choice === 1" class="correct-badge">Correct Key</span>
        </div>

        <!-- Choice 2 -->
        <div class="choice-row" :class="{ 'is-correct': question.correct_choice === 2 }">
          <label class="radio-wrapper" :title="'Set Choice 2 as correct answer'">
            <input 
              v-model="question.correct_choice" 
              type="radio" 
              :name="`correct-choice-${index}`" 
              :value="2" 
              :disabled="readOnly"
            />
            <span class="choice-tag">2</span>
          </label>
          <input 
            v-model="question.choice_2"
            type="text" 
            class="choice-input" 
            placeholder="Option 2 text..." 
            :disabled="readOnly"
            maxlength="500"
            required
          />
          <span v-if="question.correct_choice === 2" class="correct-badge">Correct Key</span>
        </div>

        <!-- Choice 3 -->
        <div class="choice-row" :class="{ 'is-correct': question.correct_choice === 3 }">
          <label class="radio-wrapper" :title="'Set Choice 3 as correct answer'">
            <input 
              v-model="question.correct_choice" 
              type="radio" 
              :name="`correct-choice-${index}`" 
              :value="3" 
              :disabled="readOnly"
            />
            <span class="choice-tag">3</span>
          </label>
          <input 
            v-model="question.choice_3"
            type="text" 
            class="choice-input" 
            placeholder="Option 3 text..." 
            :disabled="readOnly"
            maxlength="500"
            required
          />
          <span v-if="question.correct_choice === 3" class="correct-badge">Correct Key</span>
        </div>

        <!-- Choice 4 -->
        <div class="choice-row" :class="{ 'is-correct': question.correct_choice === 4 }">
          <label class="radio-wrapper" :title="'Set Choice 4 as correct answer'">
            <input 
              v-model="question.correct_choice" 
              type="radio" 
              :name="`correct-choice-${index}`" 
              :value="4" 
              :disabled="readOnly"
            />
            <span class="choice-tag">4</span>
          </label>
          <input 
            v-model="question.choice_4"
            type="text" 
            class="choice-input" 
            placeholder="Option 4 text..." 
            :disabled="readOnly"
            maxlength="500"
            required
          />
          <span v-if="question.correct_choice === 4" class="correct-badge">Correct Key</span>
        </div>
      </div>
    </div>

    <!-- Essay Question Note -->
    <div v-else class="essay-notice">
      <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="essay-icon"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg>
      <span>Students will provide a freeform text response. Essay questions are manually graded by faculty after submission.</span>
    </div>
  </div>
</template>

<style scoped>
.question-editor-card {
  background-color: var(--color-neutral-surface);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-lg);
  padding: var(--spacing-lg);
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
  transition: border-color 0.2s;
}

.question-editor-card:hover {
  border-color: var(--color-primary-light);
}

.card-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: var(--spacing-sm);
  border-bottom: 1px solid var(--color-neutral-surface-variant);
  padding-bottom: var(--spacing-sm);
}

.top-left {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
}

.question-number-badge {
  font-family: var(--font-family-display, 'Inter', sans-serif);
  font-size: 13px;
  font-weight: 700;
  background-color: var(--color-primary);
  color: var(--color-neutral-surface);
  padding: 4px 10px;
  border-radius: var(--rounded-sm);
}

.type-toggle-group {
  display: flex;
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-md);
  overflow: hidden;
}

.type-toggle-btn {
  padding: 4px 10px;
  font-size: 12px;
  font-weight: 600;
  background: var(--color-neutral-bg);
  border: none;
  color: var(--color-text-secondary);
  cursor: pointer;
  transition: all 0.2s;
}

.type-toggle-btn.active {
  background-color: var(--color-primary-light);
  color: var(--color-primary-dark);
}

.top-right {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
}

.marks-input-group {
  display: flex;
  align-items: center;
  gap: 6px;
}

.marks-label {
  font-size: 13px;
  font-weight: 600;
  color: var(--color-text-secondary);
}

.marks-input {
  width: 60px;
  padding: 4px 8px;
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-md);
  font-size: 13px;
  font-weight: 600;
  text-align: center;
}

.marks-input:focus {
  outline: none;
  border-color: var(--color-primary);
}

.order-controls {
  display: flex;
  gap: 4px;
}

.btn-control {
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid var(--color-divider);
  background-color: var(--color-neutral-bg);
  border-radius: var(--rounded-sm);
  color: var(--color-text-primary);
  font-weight: 700;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-control:disabled {
  opacity: 0.3;
  cursor: not-allowed;
}

.btn-control:not(:disabled):hover {
  background-color: var(--color-neutral-surface-variant);
  border-color: var(--color-primary);
}

.btn-delete:hover {
  background-color: #FEE2E2;
  color: #B91C1C;
  border-color: #FCA5A5;
}

.prompt-group {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
}

.field-label {
  font-size: 13px;
  font-weight: 600;
  color: var(--color-text-primary);
}

.required {
  color: var(--color-error);
}

.prompt-textarea {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-md);
  font-family: var(--font-family-body);
  font-size: 14px;
  color: var(--color-text-primary);
  resize: vertical;
}

.prompt-textarea:focus {
  outline: none;
  border-color: var(--color-primary);
}

.choices-container {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-sm);
}

.choices-heading {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.choices-hint {
  font-size: 12px;
  color: var(--color-text-secondary);
}

.choices-list {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
}

.choice-row {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  padding: 6px 10px;
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-md);
  background-color: var(--color-neutral-bg);
  transition: all 0.2s;
}

.choice-row.is-correct {
  border-color: #10B981;
  background-color: #ECFDF5;
}

.radio-wrapper {
  display: flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
}

.choice-tag {
  font-size: 12px;
  font-weight: 700;
  color: var(--color-text-secondary);
}

.choice-input {
  flex: 1;
  padding: 6px 10px;
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-sm);
  background-color: var(--color-neutral-surface);
  font-size: 13px;
  color: var(--color-text-primary);
}

.choice-input:focus {
  outline: none;
  border-color: var(--color-primary);
}

.correct-badge {
  font-size: 11px;
  font-weight: 700;
  color: #065F46;
  background-color: #A7F3D0;
  padding: 2px 8px;
  border-radius: var(--rounded-full);
}

.essay-notice {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  padding: 10px 14px;
  background-color: var(--color-neutral-surface-variant);
  border-radius: var(--rounded-md);
  font-size: 13px;
  color: var(--color-text-secondary);
}

.essay-icon {
  color: var(--color-primary);
  flex-shrink: 0;
}
</style>
