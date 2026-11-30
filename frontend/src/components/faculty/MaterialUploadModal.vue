<script setup lang="ts">
import { ref, watch } from 'vue'
import Modal from '../common/Modal.vue'
import { useApiV1ContentsCreate } from '../../api/contents/contents'
import { useNotifications } from '../../utils/notifications'

const props = defineProps<{
  isOpen: boolean
  courseCode: string
}>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'success'): void
}>()

const { success: showSuccess, error: showError } = useNotifications()
const { mutateAsync: uploadMaterial } = useApiV1ContentsCreate()

const title = ref('')
const selectedFile = ref<File | null>(null)
const fileName = ref('')
const fileSize = ref('')
const validationError = ref('')
const isSubmitting = ref(false)

const MAX_FILE_SIZE = 50 * 1024 * 1024 // 50MB

const resetForm = () => {
  title.value = ''
  selectedFile.value = null
  fileName.value = ''
  fileSize.value = ''
  validationError.value = ''
  isSubmitting.value = false
}

watch(() => props.isOpen, (open) => {
  if (open) {
    resetForm()
  }
})

const formatBytes = (bytes: number): string => {
  if (bytes === 0) return '0 Bytes'
  const k = 1024
  const sizes = ['Bytes', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

const handleFileChange = (event: Event) => {
  validationError.value = ''
  const target = event.target as HTMLInputElement
  if (!target.files || target.files.length === 0) {
    selectedFile.value = null
    return
  }

  const file = target.files[0]
  
  // Extension check
  if (!file.name.toLowerCase().endsWith('.pdf')) {
    validationError.value = 'Only PDF documents (.pdf) are allowed.'
    selectedFile.value = null
    target.value = ''
    return
  }

  // MIME check (if provided by browser)
  if (file.type && file.type !== 'application/pdf') {
    validationError.value = 'Invalid file format. File must be a valid PDF.'
    selectedFile.value = null
    target.value = ''
    return
  }

  // File size check
  if (file.size > MAX_FILE_SIZE) {
    validationError.value = `File size (${formatBytes(file.size)}) exceeds the maximum allowed 50 MB.`
    selectedFile.value = null
    target.value = ''
    return
  }

  selectedFile.value = file
  fileName.value = file.name
  fileSize.value = formatBytes(file.size)

  // Auto-fill title from filename if title is empty
  if (!title.value) {
    title.value = file.name.replace(/\.[^/.]+$/, '').replace(/[_-]/g, ' ')
  }
}

const handleSubmit = async () => {
  validationError.value = ''

  if (!title.value.trim()) {
    validationError.value = 'Please enter a title for the material.'
    return
  }

  if (!selectedFile.value) {
    validationError.value = 'Please select a PDF document to upload.'
    return
  }

  isSubmitting.value = true
  try {
    await uploadMaterial({
      courseCode: props.courseCode,
      data: {
        title: title.value.trim(),
        file: selectedFile.value as unknown as Blob
      }
    })

    showSuccess('Course material uploaded successfully.')
    emit('success')
    emit('close')
  } catch (err: any) {
    const errorDetail = err.response?.data?.detail || err.response?.data?.file?.[0] || 'Failed to upload material.'
    validationError.value = errorDetail
    showError(errorDetail)
  } finally {
    isSubmitting.value = false
  }
}
</script>

<template>
  <Modal 
    :is-open="isOpen" 
    title="Upload Course Material"
    @close="emit('close')"
  >
    <form @submit.prevent="handleSubmit" class="upload-form">
      <div v-if="validationError" class="form-error-alert">
        <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>
        <span>{{ validationError }}</span>
      </div>

      <div class="form-group">
        <label for="material-title" class="form-label">Material Title <span class="required">*</span></label>
        <input 
          id="material-title"
          v-model="title"
          type="text"
          class="form-input"
          placeholder="e.g. Lecture 1: Course Overview & Architecture"
          maxlength="200"
          required
        />
        <span class="form-hint">Maximum 200 characters</span>
      </div>

      <div class="form-group">
        <label class="form-label">PDF File Attachment <span class="required">*</span></label>
        
        <div class="file-dropzone" :class="{ 'has-file': selectedFile }">
          <input 
            id="pdf-file-input"
            type="file" 
            accept=".pdf,application/pdf"
            class="file-input-hidden"
            @change="handleFileChange"
          />
          <label for="pdf-file-input" class="file-dropzone-label">
            <div class="upload-icon">
              <svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="17 8 12 3 7 8"></polyline><line x1="12" y1="3" x2="12" y2="15"></line></svg>
            </div>
            <div class="upload-text">
              <span v-if="!selectedFile" class="prompt-text">
                <strong>Click to upload</strong> or drag and drop
              </span>
              <span v-else class="file-info-text">
                <strong>{{ fileName }}</strong> ({{ fileSize }})
              </span>
              <span class="file-limits">PDF documents only (max 50 MB)</span>
            </div>
          </label>
        </div>
      </div>

      <div class="modal-actions">
        <button 
          type="button" 
          class="btn-cancel" 
          :disabled="isSubmitting"
          @click="emit('close')"
        >
          Cancel
        </button>
        <button 
          type="submit" 
          class="btn-submit" 
          :disabled="isSubmitting || !selectedFile || !title.trim()"
        >
          <span v-if="isSubmitting" class="spinner-sm"></span>
          <span>{{ isSubmitting ? 'Uploading...' : 'Upload Material' }}</span>
        </button>
      </div>
    </form>
  </Modal>
</template>

<style scoped>
.upload-form {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-lg);
}

.form-error-alert {
  padding: 10px 14px;
  background-color: #FEF2F2;
  border: 1px solid #FCA5A5;
  border-radius: var(--rounded-md);
  color: #B91C1C;
  font-size: 13px;
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
}

.form-label {
  font-size: 14px;
  font-weight: 600;
  color: var(--color-text-primary);
}

.required {
  color: var(--color-error);
}

.form-input {
  padding: 10px 14px;
  background-color: var(--color-neutral-surface);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-md);
  font-size: 14px;
  color: var(--color-text-primary);
  font-family: var(--font-family-body);
  transition: border-color 0.2s;
}

.form-input:focus {
  outline: none;
  border-color: var(--color-primary);
}

.form-hint {
  font-size: 12px;
  color: var(--color-text-secondary);
}

.file-dropzone {
  border: 2px dashed var(--color-divider);
  border-radius: var(--rounded-lg);
  background-color: var(--color-neutral-bg);
  padding: var(--spacing-lg);
  text-align: center;
  transition: all 0.2s;
  position: relative;
}

.file-dropzone:hover, .file-dropzone.has-file {
  border-color: var(--color-primary);
  background-color: var(--color-neutral-surface-variant);
}

.file-input-hidden {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  opacity: 0;
  cursor: pointer;
}

.file-dropzone-label {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--spacing-sm);
  cursor: pointer;
}

.upload-icon {
  color: var(--color-primary);
}

.upload-text {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.prompt-text {
  font-size: 14px;
  color: var(--color-text-primary);
}

.file-info-text {
  font-size: 14px;
  color: var(--color-primary-dark);
}

.file-limits {
  font-size: 12px;
  color: var(--color-text-secondary);
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: var(--spacing-sm);
  margin-top: var(--spacing-md);
  border-top: 1px solid var(--color-divider);
  padding-top: var(--spacing-md);
}

.btn-cancel {
  padding: 10px 16px;
  background-color: var(--color-neutral-surface);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-md);
  color: var(--color-text-primary);
  font-weight: 500;
  cursor: pointer;
}

.btn-cancel:hover {
  background-color: var(--color-neutral-surface-variant);
}

.btn-submit {
  padding: 10px 20px;
  background-color: var(--color-primary);
  color: var(--color-neutral-surface);
  border: none;
  border-radius: var(--rounded-md);
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
  cursor: pointer;
  transition: background-color 0.2s;
}

.btn-submit:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-submit:not(:disabled):hover {
  background-color: var(--color-primary-dark);
}

.spinner-sm {
  width: 14px;
  height: 14px;
  border: 2px solid white;
  border-top-color: transparent;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>
