<script setup lang="ts">
import { useQueryClient } from '@tanstack/vue-query'
import { 
  useApiV1CoursesCurriculumLevelsSlotsList,
  useApiV1CoursesCurriculumLevelsSlotsCreate,
  useApiV1CoursesCurriculumLevelsSlotsDestroy,
  useApiV1CoursesCurriculumLevelsSlotsPartialUpdate,
  getApiV1CoursesCurriculumLevelsSlotsListQueryKey
} from '../../api/course-slots/course-slots'
import { useApiV1CoursesList } from '../../api/courses/courses'
import type { CurriculumLevel } from '../../api/model/curriculumLevel'
import type { CourseSlot } from '../../api/model/courseSlot'

const props = defineProps<{
  curriculumId: number
  level: CurriculumLevel
}>()

const queryClient = useQueryClient()

const { data: coursesResponse } = useApiV1CoursesList()
const { data: slotsResponse, isLoading: isLoadingSlots } = useApiV1CoursesCurriculumLevelsSlotsList(
  props.curriculumId.toString(), 
  props.level.id!.toString()
)

const { mutateAsync: createSlot } = useApiV1CoursesCurriculumLevelsSlotsCreate()
const { mutateAsync: destroySlot } = useApiV1CoursesCurriculumLevelsSlotsDestroy()
const { mutateAsync: updateSlot } = useApiV1CoursesCurriculumLevelsSlotsPartialUpdate()

const addSlot = async (type: 'REQUIRED' | 'ELECTIVE', semester: string) => {
  try {
    await createSlot({ 
      curriculumPk: props.curriculumId.toString(), 
      levelPk: props.level.id!.toString(), 
      data: { type, semester, course: null, curriculum_level: props.level.id! } as unknown as CourseSlot 
    })
    queryClient.invalidateQueries({ queryKey: getApiV1CoursesCurriculumLevelsSlotsListQueryKey(props.curriculumId.toString(), props.level.id!.toString()) })
  } catch (err) {
    console.error('Failed to add slot', err)
    alert('Failed to add slot.')
  }
}

const removeSlot = async (slotId: number) => {
  if (confirm('Remove this slot?')) {
    try {
      await destroySlot({ curriculumPk: props.curriculumId.toString(), levelPk: props.level.id!.toString(), id: slotId })
      queryClient.invalidateQueries({ queryKey: getApiV1CoursesCurriculumLevelsSlotsListQueryKey(props.curriculumId.toString(), props.level.id!.toString()) })
    } catch (err) {
      console.error('Failed to remove slot', err)
      alert('Failed to remove slot.')
    }
  }
}

const assignCourse = async (slotId: number, courseCode: string) => {
  try {
    await updateSlot({ 
      curriculumPk: props.curriculumId.toString(), 
      levelPk: props.level.id!.toString(), 
      id: slotId, 
      data: { course: courseCode } 
    })
    queryClient.invalidateQueries({ queryKey: getApiV1CoursesCurriculumLevelsSlotsListQueryKey(props.curriculumId.toString(), props.level.id!.toString()) })
  } catch (err) {
    console.error('Failed to assign course to slot', err)
    alert('Failed to assign course.')
  }
}
</script>

<template>
  <div class="level-card">
    <div class="level-header">
      <h4>Level {{ level.level_number }}</h4>
      <span class="meta-tag">Min Credits: {{ level.min_credits }}</span>
    </div>
    
    <div v-if="isLoadingSlots" style="padding: 12px; color: #666; font-size: 0.9rem;">
      Loading slots...
    </div>

    <div class="slots-container" v-else>
      <div v-for="slot in slotsResponse?.data || []" :key="slot.id" class="slot-card" :class="slot.type?.toLowerCase()">
        <div class="slot-header">
          <span class="slot-type">{{ slot.type }}</span>
          <span class="slot-sem">Sem {{ slot.semester }}</span>
          <button class="btn-icon-small" @click="removeSlot(slot.id!)" title="Remove Slot">&times;</button>
        </div>
        
        <div class="slot-body">
          <select 
            :value="slot.course || ''" 
            @change="assignCourse(slot.id!, ($event.target as HTMLSelectElement).value)"
            class="course-select"
          >
            <option value="">-- Unassigned --</option>
            <option v-for="c in coursesResponse?.data || []" :key="c.course_code" :value="c.course_code">
              {{ c.course_code.toUpperCase() }} - {{ c.course_name }}
            </option>
          </select>
        </div>
      </div>
      
      <div class="add-slot-actions">
        <button class="btn-outline" @click="addSlot('REQUIRED', '1')">+ Req Slot</button>
        <button class="btn-outline" @click="addSlot('ELECTIVE', '1')">+ Elec Slot</button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.level-card {
  background: var(--color-neutral-bg, #fff);
  border: 1px solid var(--color-divider, #eee);
  border-radius: var(--rounded-lg, 8px);
  padding: 16px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}

.level-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid var(--color-divider, #eee);
  padding-bottom: 12px;
  margin-bottom: 16px;
}

.level-header h4 {
  margin: 0;
  color: var(--color-text-primary, #333);
}

.meta-tag {
  font-size: 0.75rem;
  background: var(--color-neutral-surface-variant, #f1f5f9);
  padding: 4px 8px;
  border-radius: 12px;
  color: var(--color-text-secondary, #475569);
}

.slots-container {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.slot-card {
  border: 1px solid var(--color-divider, #eee);
  border-radius: 6px;
  padding: 12px;
  background: #fafafa;
}

.slot-card.required {
  border-left: 4px solid var(--color-primary, #0056b3);
}

.slot-card.elective {
  border-left: 4px solid #10b981; /* green */
}

.slot-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.slot-type {
  font-size: 0.75rem;
  font-weight: 700;
  color: var(--color-text-secondary, #666);
}

.slot-sem {
  font-size: 0.75rem;
  color: var(--color-text-secondary, #666);
}

.btn-icon-small {
  background: none;
  border: none;
  color: #ef4444;
  cursor: pointer;
  font-size: 1.1rem;
  line-height: 1;
}

.course-select {
  width: 100%;
  padding: 6px;
  border: 1px solid var(--color-divider, #ccc);
  border-radius: 4px;
}

.add-slot-actions {
  display: flex;
  gap: 8px;
  margin-top: 8px;
}

.btn-outline {
  flex: 1;
  background: transparent;
  border: 1px dashed var(--color-divider, #ccc);
  padding: 6px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.8rem;
  color: var(--color-text-secondary, #666);
}

.btn-outline:hover {
  background: var(--color-neutral-surface-variant, #f9f9f9);
}
</style>
