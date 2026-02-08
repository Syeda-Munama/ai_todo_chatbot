'use client';

import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/src/context/auth-context';
import { useTasks } from '@/src/hooks/useTasks';
import { Task } from '@/src/lib/types';
import TaskList from '@/src/components/tasks/TaskList';
import TaskForm from '@/src/components/tasks/TaskForm';
import Button from '@/src/components/ui/Button';
import Link from 'next/link';

const TasksPage = () => {
  const router = useRouter();
  const { isAuthenticated, error: authError } = useAuth();
  const { tasks, loading, error: tasksError, createTask, updateTask, deleteTask, toggleTaskCompletion, clearError } = useTasks();
  const [showForm, setShowForm] = useState(false);
  const [editingTask, setEditingTask] = useState<Task | null>(null);

  const error = tasksError || authError;

  // Redirect to sign-in if not authenticated
  useEffect(() => {
    if (!isAuthenticated()) {
      router.push('/sign-in');
    }
  }, [isAuthenticated, router]);

  const handleCreateTask = async (formData: any) => {
    try {
      await createTask(formData);
      setShowForm(false);
    } catch (err) {
      // Error is handled by the hook
    }
  };

  const handleUpdateTask = async (formData: any) => {
    if (!editingTask) return;

    try {
      await updateTask(editingTask.id, formData);
      setEditingTask(null);
      setShowForm(false);
    } catch (err) {
      // Error is handled by the hook
    }
  };

  const handleToggleComplete = async (id: string) => {
    try {
      await toggleTaskCompletion(id);
    } catch (err) {
      // Error is handled by the hook
    }
  };

  const handleDelete = async (id: string) => {
    if (window.confirm('Are you sure you want to delete this task?')) {
      try {
        await deleteTask(id);
      } catch (err) {
        // Error is handled by the hook
      }
    }
  };

  const handleEdit = (task: Task) => {
    setEditingTask(task);
    setShowForm(true);
  };

  const handleSubmitForm = (formData: any) => {
    if (editingTask) {
      handleUpdateTask(formData);
    } else {
      handleCreateTask(formData);
    }
  };

  if (!isAuthenticated()) {
    return null; // Redirecting in useEffect
  }

  // Calculate stats
  const totalTasks = tasks.length;
  const completedTasks = tasks.filter(task => task.completed).length;
  const progress = totalTasks > 0 ? (completedTasks / totalTasks) * 100 : 0;

  return (
    <div className="min-h-screen pb-12">
      {/* Header */}
      <div className="glass-dark border-b border-gray-800">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
            <div className="space-y-2">
              <h1 className="text-4xl font-bold text-white">My Tasks</h1>
              <p className="text-gray-400">
                {totalTasks === 0
                  ? 'Start by creating your first task!'
                  : `${completedTasks} of ${totalTasks} tasks completed`
                }
              </p>
            </div>
            <div className="flex flex-wrap gap-3">
              <Button
                onClick={() => {
                  setEditingTask(null);
                  setShowForm(!showForm);
                }}
                variant={showForm ? 'secondary' : 'primary'}
                icon={
                  showForm ? (
                    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                    </svg>
                  ) : (
                    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                    </svg>
                  )
                }
              >
                {showForm ? 'Cancel' : 'Add Task'}
              </Button>
              <Link href="/chat">
                <Button
                  variant="outline"
                  icon={
                    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
                    </svg>
                  }
                >
                  Chat with AI
                </Button>
              </Link>
              <Link href="/dashboard">
                <Button
                  variant="outline"
                  icon={
                    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" />
                    </svg>
                  }
                >
                  Dashboard
                </Button>
              </Link>
            </div>
          </div>

          {/* Progress Bar */}
          {totalTasks > 0 && (
            <div className="mt-6 space-y-2">
              <div className="flex justify-between text-sm text-gray-400">
                <span>Progress</span>
                <span className="font-semibold text-gray-300">{Math.round(progress)}%</span>
              </div>
              <div className="progress-bar">
                <div
                  className="progress-bar-fill"
                  style={{ width: `${progress}%` }}
                ></div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {error && (
          <div className="mb-6 flex items-center gap-3 p-4 bg-red-500/10 border border-red-500/30 rounded-xl text-red-400 shadow-lg animate-fade-in">
            <svg className="w-6 h-6 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
            </svg>
            <div className="flex-grow">
              <p className="font-semibold">Error</p>
              <p className="text-sm opacity-90">{error}</p>
            </div>
            <button
              onClick={clearError}
              className="p-2 hover:bg-red-500/20 rounded-lg transition-colors"
            >
              <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
        )}

        {showForm && (
          <div className="mb-8 animate-scale-in">
            <TaskForm
              initialData={editingTask ? {
                title: editingTask.title,
                description: editingTask.description,
                completed: editingTask.completed
              } : undefined}
              onSubmit={handleSubmitForm}
              onCancel={() => {
                setShowForm(false);
                setEditingTask(null);
              }}
            />
          </div>
        )}

        <div className="bg-gray-900/50 backdrop-blur-sm rounded-2xl p-6 shadow-2xl border border-gray-800">
          <TaskList
            tasks={tasks}
            onToggleComplete={handleToggleComplete}
            onDelete={handleDelete}
            onEdit={handleEdit}
            loading={loading}
            emptyState={
              <div className="text-center py-16">
                <div className="inline-flex items-center justify-center w-24 h-24 mb-6 rounded-full bg-gray-800/50">
                  <svg className="w-12 h-12 text-gray-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" />
                  </svg>
                </div>
                <h3 className="text-2xl font-bold text-gray-300 mb-2">No tasks yet</h3>
                <p className="text-gray-500 text-lg mb-6">
                  Start by creating your first task and get organized!
                </p>
                <Button
                  onClick={() => setShowForm(true)}
                  icon={
                    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                    </svg>
                  }
                >
                  Create Your First Task
                </Button>
              </div>
            }
          />
        </div>
      </div>
    </div>
  );
};

export default TasksPage;
