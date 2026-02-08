import React from 'react';
import { Task } from '@/src/lib/types';
import Button from '../ui/Button';

interface TaskItemProps {
  task: Task;
  onToggleComplete: (id: string) => void;
  onDelete: (id: string) => void;
  onEdit: (task: Task) => void;
}

const TaskItem: React.FC<TaskItemProps> = ({
  task,
  onToggleComplete,
  onDelete,
  onEdit
}) => {
  return (
    <div className={`
      task-item group relative
      bg-gray-900/50 backdrop-blur-sm
      border ${task.completed ? 'border-emerald-900/50' : 'border-gray-800'}
      rounded-xl p-5 mb-3
      shadow-lg
      transition-all duration-300
      ${task.completed ? 'opacity-60' : 'opacity-100'}
    `}>
      {/* Subtle glow effect on hover */}
      <div className={`
        absolute inset-0 rounded-xl
        bg-gradient-to-r from-blue-500/0 via-blue-500/5 to-purple-500/0
        opacity-0 group-hover:opacity-100
        transition-opacity duration-300
        pointer-events-none
      `}></div>

      <div className="relative flex items-start gap-4">
        {/* Custom Checkbox */}
        <div className="flex-shrink-0 pt-1">
          <button
            onClick={() => onToggleComplete(task.id)}
            className={`
              w-6 h-6 rounded-lg
              border-2 flex items-center justify-center
              transition-all duration-200
              ${task.completed
                ? 'bg-emerald-500 border-emerald-500'
                : 'border-gray-600 hover:border-blue-500 bg-gray-800'
              }
            `}
            aria-label={task.completed ? 'Mark as incomplete' : 'Mark as complete'}
          >
            {task.completed && (
              <svg className="w-4 h-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
              </svg>
            )}
          </button>
        </div>

        {/* Task Content */}
        <div className="flex-grow min-w-0">
          <h3 className={`
            text-base font-semibold mb-1
            ${task.completed
              ? 'line-through text-gray-500'
              : 'text-gray-100'
            }
            transition-all duration-200
          `}>
            {task.title}
          </h3>

          {task.description && (
            <p className={`
              text-sm mb-2 leading-relaxed
              ${task.completed
                ? 'line-through text-gray-600'
                : 'text-gray-400'
              }
              transition-all duration-200
            `}>
              {task.description}
            </p>
          )}

          {/* Task Meta */}
          <div className="flex items-center gap-3 text-xs text-gray-500">
            <div className="flex items-center gap-1">
              <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
              </svg>
              <span>{new Date(task.createdAt).toLocaleDateString('en-US', {
                month: 'short',
                day: 'numeric',
                year: 'numeric'
              })}</span>
            </div>

            {task.completed && (
              <span className="badge badge-success gap-1">
                <svg className="w-3 h-3" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                </svg>
                Completed
              </span>
            )}
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex items-center gap-2 opacity-0 group-hover:opacity-100 transition-opacity duration-200">
          <Button
            variant="outline"
            size="sm"
            onClick={() => onEdit(task)}
            icon={
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
              </svg>
            }
          >
            Edit
          </Button>
          <Button
            variant="danger"
            size="sm"
            onClick={() => onDelete(task.id)}
            icon={
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
              </svg>
            }
          >
            Delete
          </Button>
        </div>
      </div>

      {/* Progress bar for completed tasks */}
      {task.completed && (
        <div className="absolute bottom-0 left-0 right-0 h-0.5 bg-gradient-to-r from-emerald-500 to-emerald-600 rounded-b-xl"></div>
      )}
    </div>
  );
};

export default TaskItem;
