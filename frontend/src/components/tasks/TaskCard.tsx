import React from 'react';
import { Task } from '@/src/lib/types';
import Card from '../ui/Card';
import Button from '../ui/Button';

interface TaskCardProps {
  task: Task;
  onToggleComplete: (id: string) => void;
  onDelete: (id: string) => void;
  onEdit: (task: Task) => void;
}

const TaskCard: React.FC<TaskCardProps> = ({
  task,
  onToggleComplete,
  onDelete,
  onEdit
}) => {
  return (
    <Card className={`transition-all duration-200 ${task.completed ? 'bg-green-50 border-green-200' : 'bg-white'}`}>
      <div className="p-6 pb-0">
        <div className="flex justify-between items-start">
          <div>
            <h3 className={`text-2xl font-semibold leading-none tracking-tight ${task.completed ? 'line-through text-gray-500' : ''}`}>
              {task.title}
            </h3>
            <div className="flex items-center mt-1">
              <input
                type="checkbox"
                checked={task.completed}
                onChange={() => onToggleComplete(task.id)}
                className="h-4 w-4 text-blue-600 rounded focus:ring-blue-500"
              />
              <span className="ml-2 text-sm text-gray-500">
                {task.completed ? 'Completed' : 'Mark as complete'}
              </span>
            </div>
          </div>
        </div>
      </div>

      <div className="p-6 pt-0">
        {task.description && (
          <p className={`mb-3 ${task.completed ? 'line-through text-gray-400' : 'text-gray-600'}`}>
            {task.description}
          </p>
        )}

        <div className="flex justify-between items-center text-sm text-gray-500">
          <span>Created: {new Date(task.createdAt).toLocaleDateString()}</span>
          <span>Updated: {new Date(task.updatedAt).toLocaleDateString()}</span>
        </div>
      </div>

      <div className="flex items-center p-6 pt-0">
        <div className="flex justify-end space-x-2 ml-auto">
          <Button
            variant="outline"
            size="sm"
            onClick={() => onEdit(task)}
          >
            Edit
          </Button>
          <Button
            variant="danger"
            size="sm"
            onClick={() => onDelete(task.id)}
          >
            Delete
          </Button>
        </div>
      </div>
    </Card>
  );
};

export default TaskCard;