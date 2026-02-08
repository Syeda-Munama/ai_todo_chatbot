import React, { useState, useEffect } from 'react';
import { TaskFormData } from '@/src/lib/types';
import Button from '../ui/Button';
import Input from '../ui/Input';
import Card from '../ui/Card';

interface TaskFormProps {
  initialData?: TaskFormData;
  onSubmit: (data: TaskFormData) => void;
  onCancel: () => void;
  submitLabel?: string;
  cancelLabel?: string;
}

const TaskForm: React.FC<TaskFormProps> = ({
  initialData = { title: '', description: '', completed: false },
  onSubmit,
  onCancel,
  submitLabel = 'Save Task',
  cancelLabel = 'Cancel'
}) => {
  const [formData, setFormData] = useState<TaskFormData>(initialData);
  const [error, setError] = useState('');

  // Only update formData when initialData actually changes (not on every render)
  useEffect(() => {
    setFormData(initialData);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [initialData?.title, initialData?.description, initialData?.completed]);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();

    if (!formData.title.trim()) {
      setError('Title is required');
      return;
    }

    setError('');
    onSubmit(formData);
  };

  return (
    <Card className="bg-gray-900/50 backdrop-blur-sm border-gray-800">
      <Card.Header>
        <Card.Title className="gradient-text">
          {initialData.title ? '✏️ Edit Task' : '✨ Create New Task'}
        </Card.Title>
      </Card.Header>
      <Card.Content>
        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="space-y-2">
            <label className="text-sm font-semibold text-gray-300 flex items-center gap-2">
              <svg className="w-4 h-4 text-blue-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 8h10M7 12h4m1 8l-4-4H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-3l-4 4z" />
              </svg>
              Title <span className="text-red-500">*</span>
            </label>
            <Input
              type="text"
              name="title"
              value={formData.title}
              onChange={handleChange}
              placeholder="Enter task title..."
              required
              fullWidth
              className="input-focus-effect bg-gray-800/50"
            />
          </div>

          <div className="space-y-2">
            <label className="text-sm font-semibold text-gray-300 flex items-center gap-2">
              <svg className="w-4 h-4 text-blue-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
              Description
            </label>
            <textarea
              name="description"
              value={formData.description || ''}
              onChange={handleChange}
              placeholder="Add a description (optional)..."
              className={`
                flex min-h-[100px] w-full rounded-lg
                border-2 border-gray-700 bg-gray-800/50
                px-4 py-3 text-sm text-gray-100
                placeholder:text-gray-500
                focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20
                disabled:cursor-not-allowed disabled:opacity-50
                transition-all duration-200
                input-focus-effect
              `}
              rows={3}
            />
          </div>

          <div className="flex items-center gap-3 p-4 bg-gray-800/50 rounded-lg border border-gray-700">
            <input
              type="checkbox"
              id="completed"
              name="completed"
              checked={formData.completed || false}
              onChange={(e) => setFormData(prev => ({
                ...prev,
                completed: e.target.checked
              }))}
              className="w-5 h-5 text-blue-500 rounded focus:ring-blue-500 focus:ring-2 bg-gray-700 border-gray-600"
            />
            <label htmlFor="completed" className="text-sm font-medium text-gray-300 cursor-pointer select-none">
              Mark as completed
            </label>
          </div>

          {error && (
            <div className="flex items-center gap-2 p-3 bg-red-500/10 border border-red-500/30 rounded-lg text-red-400 text-sm animate-fade-in">
              <svg className="w-5 h-5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
              </svg>
              {error}
            </div>
          )}

          <div className="flex gap-3 pt-4">
            <Button
              type="submit"
              className="flex-1"
              icon={
                <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                </svg>
              }
            >
              {submitLabel}
            </Button>
            <Button
              type="button"
              variant="outline"
              className="flex-1"
              onClick={onCancel}
              icon={
                <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              }
            >
              {cancelLabel}
            </Button>
          </div>
        </form>
      </Card.Content>
    </Card>
  );
};

export default TaskForm;
