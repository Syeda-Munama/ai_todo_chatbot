import { useState, useEffect } from 'react';
import { tasksApi } from '@/src/lib/api';
import { Task } from '@/src/lib/types';

interface UseTasksReturn {
  tasks: Task[];
  loading: boolean;
  error: string | null;
  fetchTasks: () => Promise<void>;
  createTask: (taskData: Partial<Task>) => Promise<void>;
  updateTask: (id: string, taskData: Partial<Task>) => Promise<void>;
  deleteTask: (id: string) => Promise<void>;
  toggleTaskCompletion: (id: string) => Promise<void>;
  clearError: () => void;
}

export const useTasks = (): UseTasksReturn => {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchTasks = async () => {
    try {
      setLoading(true);
      setError(null);

      const response = await tasksApi.getAll();
      if (response.data) {
        // Backend returns array directly, not wrapped in { tasks: [] }
        setTasks(Array.isArray(response.data) ? response.data : []);
      } else if (response.error) {
        setError(response.error);
      }
    } catch (err: any) {
      setError(err.message || 'Failed to fetch tasks');
    } finally {
      setLoading(false);
    }
  };

  const createTask = async (taskData: Partial<Task>) => {
    try {
      setError(null);
      const response = await tasksApi.create(taskData as any);

      if (response.data) {
        // Backend returns task directly, not wrapped in { task: {...} }
        const newTask = response.data as any;
        setTasks(prev => [...prev, newTask]);
      } else if (response.error) {
        setError(response.error);
      }
    } catch (err: any) {
      setError(err.message || 'Failed to create task');
      throw err;
    }
  };

  const updateTask = async (id: string, taskData: Partial<Task>) => {
    try {
      setError(null);
      const response = await tasksApi.update(id, taskData);

      if (response.data) {
        // Backend returns task directly, not wrapped in { task: {...} }
        const updatedTask = response.data as any;
        setTasks(prev => prev.map(task =>
          task.id === id ? updatedTask : task
        ));
      } else if (response.error) {
        setError(response.error);
      }
    } catch (err: any) {
      setError(err.message || 'Failed to update task');
      throw err;
    }
  };

  const deleteTask = async (id: string) => {
    try {
      setError(null);
      const response = await tasksApi.delete(id);

      if (response.data) {
        setTasks(prev => prev.filter(task => task.id !== id));
      } else if (response.error) {
        setError(response.error);
      }
    } catch (err: any) {
      setError(err.message || 'Failed to delete task');
      throw err;
    }
  };

  const toggleTaskCompletion = async (id: string) => {
    try {
      const task = tasks.find(t => t.id === id);
      if (!task) {
        setError('Task not found');
        return;
      }

      setError(null);
      const response = await tasksApi.toggleComplete(id, !task.completed);

      if (response.data) {
        // Backend returns { id, completed, updated_at } for toggle
        const toggleResponse = response.data as any;
        setTasks(prev => prev.map(task =>
          task.id === id ? { ...task, completed: toggleResponse.completed, updatedAt: toggleResponse.updated_at } : task
        ));
      } else if (response.error) {
        setError(response.error);
      }
    } catch (err: any) {
      setError(err.message || 'Failed to update task completion status');
      throw err;
    }
  };

  const clearError = () => {
    setError(null);
  };

  // Fetch tasks on initial load
  useEffect(() => {
    fetchTasks();
  }, []);

  return {
    tasks,
    loading,
    error,
    fetchTasks,
    createTask,
    updateTask,
    deleteTask,
    toggleTaskCompletion,
    clearError
  };
};