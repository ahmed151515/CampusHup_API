<script setup lang="ts">
import { ref, computed } from 'vue'
import { useQueryClient } from '@tanstack/vue-query'
import { 
  useApiV1CoursesCurriculumList 
} from '../../api/curriculum/curriculum'
import { 
  useApiV1CoursesCurriculumLevelsList,
  useApiV1CoursesCurriculumLevelsCreate,
  getApiV1CoursesCurriculumLevelsListQueryKey
} from '../../api/curriculum-levels/curriculum-levels'
import type { Curriculum } from '../../api/model/curriculum'
import CurriculumLevelCard from './CurriculumLevelCard.vue'

const newLevelCredits = ref(15)
const activeCurriculumId = ref<number | null>(null)
const queryClient = useQueryClient()

const { data: curriculumResponse, isLoading: isLoadingCurricula } = useApiV1CoursesCurriculumList()

// We can conditionally enable the query in tanstack/vue-query v5 by passing a function or checking if activeCurriculumId is present
const { data: levelsResponse, isLoading: isLoadingLevels } = useApiV1CoursesCurriculumLevelsList(
  activeCurriculumId as any,
  {
    query: {
      enabled: computed(() => !!activeCurriculumId.value)
    }
  } as any
)

const { mutateAsync: createLevel } = useApiV1CoursesCurriculumLevelsCreate()

const handleCurriculumSelect = (event: Event) => {
  const target = event.target as HTMLSelectElement
  const val = target.value
  activeCurriculumId.value = val ? parseInt(val, 10) : null
  
  if (activeCurriculumId.value) {
    // Force refetch to ensure we trigger fetch on new ID
    queryClient.invalidateQueries({ queryKey: getApiV1CoursesCurriculumLevelsListQueryKey(activeCurriculumId.value) })
  }
}

const getActiveCurriculum = () => {
  if (!activeCurriculumId.value || !curriculumResponse.value) return null
  return curriculumResponse.value?.data?.find((c: Curriculum) => c.id === activeCurriculumId.value)
}

const addLevel = async () => {
  if (!activeCurriculumId.value) return
  const currentLevels = levelsResponse.value?.data || []
  const nextLevel = currentLevels.length + 1
  
  try {
    await createLevel({
      curriculumPk: activeCurriculumId.value,
      data: {
        level_number: nextLevel,
        min_credits: newLevelCredits.value
      } as any
    })
    queryClient.invalidateQueries({ queryKey: getApiV1CoursesCurriculumLevelsListQueryKey(activeCurriculumId.value) })
  } catch (err) {
    console.error('Failed to add level', err)
    alert('Failed to add level.')
  }
}
</script>

<template>
  <div class="curriculum-board">
    <div class="board-header">
      <div class="selector-group">
        <label for="curriculumSelect">Select Curriculum:</label>
        <select id="curriculumSelect" @change="handleCurriculumSelect">
          <option value="">-- Choose Curriculum --</option>
          <option v-for="curr in curriculumResponse?.data || []" :key="curr.id" :value="curr.id">
            {{ curr.name }} ({{ curr.catalog_year }})
          </option>
        </select>
      </div>
    </div>

    <div v-if="isLoadingCurricula" class="loading-state">
      Loading curriculum data...
    </div>
    
    <div v-else-if="activeCurriculumId" class="board-content">
      <div class="board-meta" v-if="getActiveCurriculum()">
        <h3>{{ getActiveCurriculum()?.name }}</h3>
        <p>Graduation Credits: {{ getActiveCurriculum()?.graduation_min_credits }} | Year: {{ getActiveCurriculum()?.catalog_year }}</p>
      </div>
      
      <div v-if="isLoadingLevels" class="loading-state">
        Loading levels...
      </div>
      
      <div v-else class="levels-container">
        <CurriculumLevelCard 
          v-for="level in levelsResponse?.data || []" 
          :key="level.id"
          :curriculumId="activeCurriculumId"
          :level="level"
        />
        
        <div class="add-level-card">
          <h4>Add New Level</h4>
          <div class="input-group">
            <label>Min Credits:</label>
            <input type="number" v-model="newLevelCredits" min="0" />
          </div>
          <button class="btn-primary" @click="addLevel">Add Level {{ (levelsResponse?.data?.length || 0) + 1 }}</button>
        </div>
      </div>
    </div>
    
    <div v-else class="empty-state">
      Please select a curriculum to view or edit its structure.
    </div>
  </div>
</template>

<style scoped>
.curriculum-board {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.board-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: var(--color-neutral-bg, #fff);
  padding: 16px 24px;
  border-radius: var(--rounded-lg, 8px);
  border: 1px solid var(--color-divider, #eee);
}

.selector-group {
  display: flex;
  align-items: center;
  gap: 12px;
}

.selector-group select {
  padding: 8px 12px;
  border-radius: 4px;
  border: 1px solid var(--color-divider, #ccc);
  font-size: 1rem;
}

.board-content {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.board-meta h3 {
  margin: 0 0 8px 0;
  color: var(--color-primary, #0056b3);
}

.board-meta p {
  margin: 0;
  color: var(--color-text-secondary, #666);
}

.levels-container {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 24px;
}

.add-level-card {
  border: 2px dashed var(--color-divider, #ccc);
  border-radius: var(--rounded-lg, 8px);
  padding: 24px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 16px;
  text-align: center;
  background: transparent;
}

.add-level-card h4 {
  margin: 0;
  color: var(--color-text-secondary, #666);
}

.input-group {
  display: flex;
  align-items: center;
  gap: 8px;
}

.input-group input {
  width: 60px;
  padding: 4px 8px;
  border: 1px solid var(--color-divider, #ccc);
  border-radius: 4px;
}

.btn-primary {
  background-color: var(--color-primary, #0056b3);
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: var(--rounded-md, 6px);
  cursor: pointer;
  font-weight: 500;
}

.btn-primary:hover {
  background-color: var(--color-primary-dark, #004494);
}

.empty-state {
  text-align: center;
  padding: 64px 24px;
  background: var(--color-neutral-bg, #fff);
  border-radius: var(--rounded-lg, 8px);
  color: var(--color-text-secondary, #666);
  border: 1px solid var(--color-divider, #eee);
}

.loading-state {
  text-align: center;
  padding: 24px;
  color: var(--color-text-secondary, #666);
}
</style>
