import React, { useState, useMemo, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import {
  DndContext,
  DragOverlay,
  closestCorners,
  KeyboardSensor,
  PointerSensor,
  useSensor,
  useSensors,
  useDroppable
} from '@dnd-kit/core';
import type {
  DragStartEvent,
  DragEndEvent,
  DragOverEvent
} from '@dnd-kit/core';
import {
  SortableContext,
  arrayMove,
  sortableKeyboardCoordinates,
  verticalListSortingStrategy,
  useSortable
} from '@dnd-kit/sortable';
import { CSS } from '@dnd-kit/utilities';
import { apiClient } from '@/lib/apiClient';
import { AddSlotModal, EditSlotModal } from './CurriculumSlotModals';
import type { CourseSlot } from './CurriculumSlotModals';
import './CurriculumBoard.css';

// --- Types ---
type CurriculumLevel = {
  id: number;
  curriculum: number;
  level_number: number;
  min_credits: number;
};

type Course = {
  course_code: string;
  course_name: string;
  credit_hours: number;
};

// --- Sortable Item Component ---
const SortableCourseSlot = ({ 
  slot, 
  courseDetail, 
  onEdit 
}: { 
  slot: CourseSlot; 
  courseDetail: Course | undefined; 
  onEdit: (slot: CourseSlot) => void 
}) => {
  const { attributes, listeners, setNodeRef, transform, transition, isDragging } = useSortable({ 
    id: slot.id.toString(),
    data: { slot }
  });

  const style = {
    transform: CSS.Transform.toString(transform),
    transition,
  };

  return (
    <div
      ref={setNodeRef}
      style={style}
      className={`draggable-course ${isDragging ? 'is-dragging' : ''}`}
    >
      <div 
        style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}
        {...attributes}
        {...listeners}
      >
        <span className="course-code" style={{ cursor: 'grab' }}>
          {slot.type === 'REQUIRED' ? slot.course : 'ELECTIVE SLOT'}
        </span>
        <span style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-secondary)' }}>
          {slot.semester}
        </span>
      </div>
      
      <div className="course-name" style={{ cursor: 'grab' }} {...attributes} {...listeners}>
        {slot.type === 'REQUIRED' ? courseDetail?.course_name : `${slot.eligible_courses?.length || 0} eligible courses`}
      </div>
      
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '12px' }}>
        <span className="course-credits">
          {slot.type === 'REQUIRED' ? `${courseDetail?.credit_hours || 0} Credits` : 'Variable Credits'}
        </span>
        <button 
          className="btn-outline" 
          style={{ padding: '2px 8px', fontSize: '0.75rem' }}
          onClick={(e) => {
            e.stopPropagation();
            onEdit(slot);
          }}
        >
          Edit
        </button>
      </div>
    </div>
  );
};

// --- Droppable Container Component ---
const LevelContainer = ({ 
  level, 
  slots, 
  coursesMap, 
  onAddSlot,
  onEdit 
}: { 
  level: CurriculumLevel; 
  slots: CourseSlot[]; 
  coursesMap: Record<string, Course>;
  onAddSlot: (levelId: number) => void;
  onEdit: (slot: CourseSlot) => void;
}) => {
  const slotIds = slots.map(s => s.id.toString());
  
  const totalCredits = slots.reduce((acc, slot) => {
    if (slot.type === 'REQUIRED' && slot.course && coursesMap[slot.course]) {
      return acc + coursesMap[slot.course].credit_hours;
    }
    return acc;
  }, 0);

  return (
    <div className="level-column">
      <div className="level-header">
        <div>
          <h4 className="level-title">Level {level.level_number}</h4>
          <span className="level-credits">
            {totalCredits} Required Credits (Min: {level.min_credits})
          </span>
        </div>
        <button className="btn-primary" style={{ padding: '4px 8px', fontSize: '0.875rem' }} onClick={() => onAddSlot(level.id)}>
          + Slot
        </button>
      </div>
      <SortableContext id={`level-${level.id}`} items={slotIds} strategy={verticalListSortingStrategy}>
        <div className="level-droppable-area">
          {slots.length === 0 ? (
            <div className="empty-level">Drop slots here</div>
          ) : (
            slots.map(slot => (
              <SortableCourseSlot 
                key={slot.id} 
                slot={slot} 
                courseDetail={slot.course ? coursesMap[slot.course] : undefined}
                onEdit={onEdit}
              />
            ))
          )}
        </div>
      </SortableContext>
    </div>
  );
};

// --- Trash Zone ---
const TrashZone = ({ isDragging }: { isDragging: boolean }) => {
  const { isOver, setNodeRef } = useDroppable({
    id: 'trash-zone',
  });

  if (!isDragging) return null;

  return (
    <div 
      ref={setNodeRef} 
      style={{
        position: 'fixed',
        bottom: '24px',
        left: '50%',
        backgroundColor: isOver ? 'rgba(229, 57, 53, 0.15)' : 'var(--error-light, #ffebee)',
        color: 'var(--error)',
        border: `2px dashed var(--error)`,
        borderRadius: '8px',
        fontWeight: 'bold',
        padding: '16px 32px',
        zIndex: 1000,
        transition: 'all 0.2s cubic-bezier(0.4, 0, 0.2, 1)',
        transform: isOver ? 'translateX(-50%) scale(1.05)' : 'translateX(-50%)',
        boxShadow: '0 4px 12px rgba(0,0,0,0.1)'
      }}
    >
      🗑️ Drop here to delete slot
    </div>
  );
};

// --- Main Board ---
export const CurriculumBoard: React.FC = () => {
  const { id: curriculumId } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const [activeId, setActiveId] = useState<string | null>(null);
  const [addSlotLevelId, setAddSlotLevelId] = useState<number | null>(null);
  const [editingSlot, setEditingSlot] = useState<CourseSlot | null>(null);
  
  // Local state for optimistic drag-and-drop
  const [localSlots, setLocalSlots] = useState<Record<number, CourseSlot[]>>({});

  // 1. Fetch Curriculum Levels
  const { data: levels = [], isLoading: isLoadingLevels } = useQuery({
    queryKey: ['curriculum-levels', curriculumId],
    queryFn: async () => {
      const res = await apiClient.get(`/api/v1/courses/curriculum/${curriculumId}/levels/`);
      return res.data?.results || res.data || [];
    },
    enabled: !!curriculumId
  });

  // 2. Fetch Slots for all Levels
  const { data: allSlots = [], isLoading: isLoadingSlots } = useQuery({
    queryKey: ['curriculum-slots', curriculumId],
    queryFn: async () => {
      if (levels.length === 0) return [];
      const promises = levels.map((lvl: CurriculumLevel) => 
        apiClient.get(`/api/v1/courses/curriculum/${curriculumId}/levels/${lvl.id}/slots/`)
      );
      const responses = await Promise.all(promises);
      let combined: CourseSlot[] = [];
      responses.forEach(res => {
        combined = combined.concat(res.data?.results || res.data || []);
      });
      return combined;
    },
    enabled: levels.length > 0
  });

  // 3. Fetch all courses for details mapping
  const { data: courses = [], isLoading: isLoadingCourses } = useQuery({
    queryKey: ['courses-all'],
    queryFn: async () => {
      const res = await apiClient.get('/api/v1/courses/');
      return res.data?.results || res.data || [];
    }
  });

  const coursesMap = useMemo(() => {
    const map: Record<string, Course> = {};
    courses.forEach((c: Course) => map[c.course_code] = c);
    return map;
  }, [courses]);

  // Sync server state to local state for DND
  useEffect(() => {
    const slotMap: Record<number, CourseSlot[]> = {};
    levels.forEach((l: CurriculumLevel) => {
      slotMap[l.id] = [];
    });
    allSlots.forEach((slot: CourseSlot) => {
      if (slotMap[slot.curriculum_level]) {
        slotMap[slot.curriculum_level].push(slot);
      }
    });
    setLocalSlots(slotMap);
  }, [levels, allSlots]);

  // Mutations
  const moveSlotMutation = useMutation({
    mutationFn: async ({ slotId, oldLevelId, newLevelId }: { slotId: number, oldLevelId: number, newLevelId: number }) => {
      return apiClient.patch(`/api/v1/courses/curriculum/${curriculumId}/levels/${oldLevelId}/slots/${slotId}/`, {
        curriculum_level: newLevelId
      });
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['curriculum-slots', curriculumId] })
  });

  const deleteSlotMutation = useMutation({
    mutationFn: async ({ slotId, levelId }: { slotId: number, levelId: number }) => {
      return apiClient.delete(`/api/v1/courses/curriculum/${curriculumId}/levels/${levelId}/slots/${slotId}/`);
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['curriculum-slots', curriculumId] })
  });

  // DND Handlers
  const sensors = useSensors(
    useSensor(PointerSensor),
    useSensor(KeyboardSensor, { coordinateGetter: sortableKeyboardCoordinates })
  );

  const findContainer = (id: string) => {
    for (const levelId of Object.keys(localSlots)) {
      if (localSlots[Number(levelId)].find(s => s.id.toString() === id)) {
        return Number(levelId);
      }
    }
    return null;
  };

  const handleDragStart = (event: DragStartEvent) => {
    setActiveId(event.active.id as string);
  };

  const handleDragOver = (event: DragOverEvent) => {
    const { active, over } = event;
    if (!over) return;
    
    // Ignore if over trash zone
    if (over.id === 'trash-zone') return;

    const activeIdStr = active.id as string;
    const overIdStr = over.id as string;

    const activeContainer = findContainer(activeIdStr);
    const overContainerId = overIdStr.toString().startsWith('level-') 
      ? Number(overIdStr.toString().replace('level-', ''))
      : findContainer(overIdStr);

    if (!activeContainer || !overContainerId || activeContainer === overContainerId) {
      return;
    }

    setLocalSlots((prev) => {
      const activeItems = [...prev[activeContainer]];
      const overItems = [...prev[overContainerId]];

      const activeIndex = activeItems.findIndex(s => s.id.toString() === activeIdStr);
      const activeSlot = activeItems[activeIndex];

      activeItems.splice(activeIndex, 1);
      
      let overIndex = overItems.findIndex(s => s.id.toString() === overIdStr);
      if (overIdStr.toString().startsWith('level-')) {
        overIndex = overItems.length;
      } else {
        const isBelowOverItem =
          over && active.rect.current.translated &&
          active.rect.current.translated.top > over.rect.top + over.rect.height;
        const modifier = isBelowOverItem ? 1 : 0;
        overIndex = overIndex >= 0 ? overIndex + modifier : overItems.length;
      }

      overItems.splice(overIndex, 0, { ...activeSlot, curriculum_level: overContainerId });

      return {
        ...prev,
        [activeContainer]: activeItems,
        [overContainerId]: overItems
      };
    });
  };

  const handleDragEnd = (event: DragEndEvent) => {
    const { active, over } = event;
    setActiveId(null);

    if (!over) return;

    const activeIdStr = active.id as string;
    const activeSlot = allSlots.find((s: CourseSlot) => s.id.toString() === activeIdStr);
    if (!activeSlot) return;

    // Handle Delete
    if (over.id === 'trash-zone') {
      if (window.confirm('Are you sure you want to delete this slot?')) {
        deleteSlotMutation.mutate({ slotId: activeSlot.id, levelId: activeSlot.curriculum_level });
      } else {
        // Revert local state
        queryClient.invalidateQueries({ queryKey: ['curriculum-slots', curriculumId] });
      }
      return;
    }

    const activeContainer = findContainer(activeIdStr);
    const overContainerId = over.id.toString().startsWith('level-') 
      ? Number(over.id.toString().replace('level-', ''))
      : findContainer(over.id as string);

    if (!activeContainer || !overContainerId) return;

    if (activeContainer === overContainerId) {
      // Visual reordering only
      const activeIndex = localSlots[activeContainer].findIndex(s => s.id.toString() === activeIdStr);
      const overIndex = localSlots[overContainerId].findIndex(s => s.id.toString() === over.id);
      
      if (activeIndex !== overIndex) {
        setLocalSlots((prev) => ({
          ...prev,
          [activeContainer]: arrayMove(prev[activeContainer], activeIndex, overIndex)
        }));
      }
    } else {
      // Moved to different level, persist to backend
      moveSlotMutation.mutate({
        slotId: activeSlot.id,
        oldLevelId: activeSlot.curriculum_level,
        newLevelId: overContainerId
      });
    }
  };

  if (isLoadingLevels || isLoadingSlots || isLoadingCourses) {
    return <div style={{ padding: '24px' }}>Loading curriculum board...</div>;
  }

  const activeSlot = activeId ? allSlots.find((s: CourseSlot) => s.id.toString() === activeId) : null;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: 'calc(100vh - 80px)' }}>
      <div style={{ padding: '16px 24px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', backgroundColor: 'var(--neutral-surface)', borderBottom: '1px solid var(--neutral-surface-variant)' }}>
        <div>
          <button className="btn-outline" onClick={() => navigate('/admin/curriculum')} style={{ marginRight: '16px' }}>
            ← Back
          </button>
          <span style={{ fontSize: '1.25rem', fontWeight: 600, color: 'var(--primary-dark)' }}>
            Curriculum Board
          </span>
        </div>
        <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
          ℹ️ Note: Slot order within a level is visual-only and not saved to the backend.
        </div>
      </div>
      
      <div className="curriculum-board-container" style={{ height: '100%' }}>
        <DndContext
          sensors={sensors}
          collisionDetection={closestCorners}
          onDragStart={handleDragStart}
          onDragOver={handleDragOver}
          onDragEnd={handleDragEnd}
        >
          <div className="levels-board">
            {levels.sort((a: CurriculumLevel, b: CurriculumLevel) => a.level_number - b.level_number).map((lvl: CurriculumLevel) => (
              <LevelContainer 
                key={lvl.id} 
                level={lvl} 
                slots={localSlots[lvl.id] || []} 
                coursesMap={coursesMap} 
                onAddSlot={(id) => setAddSlotLevelId(id)}
                onEdit={(slot) => setEditingSlot(slot)}
              />
            ))}
          </div>

          <TrashZone isDragging={!!activeId} />

          <DragOverlay>
            {activeSlot ? (
              <div className="draggable-course is-dragging">
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                  <span className="course-code">{activeSlot.type === 'REQUIRED' ? activeSlot.course : 'ELECTIVE'}</span>
                  <span style={{ fontSize: '0.75rem', fontWeight: 600 }}>{activeSlot.semester}</span>
                </div>
                <div className="course-name">
                  {activeSlot.type === 'REQUIRED' ? coursesMap[activeSlot.course || '']?.course_name : 'Variable Courses'}
                </div>
              </div>
            ) : null}
          </DragOverlay>
        </DndContext>
      </div>

      {curriculumId && (
        <AddSlotModal 
          isOpen={addSlotLevelId !== null} 
          onClose={() => setAddSlotLevelId(null)} 
          curriculumId={curriculumId} 
          levelId={addSlotLevelId || 0} 
        />
      )}
      
      {curriculumId && (
        <EditSlotModal
          isOpen={editingSlot !== null}
          onClose={() => setEditingSlot(null)}
          curriculumId={curriculumId}
          slot={editingSlot}
        />
      )}
    </div>
  );
};
