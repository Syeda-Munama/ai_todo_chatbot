# Quickstart Guide: Frontend Web Application for Todo Web App

## Prerequisites

Before starting the frontend implementation, ensure you have:

- Node.js 18+ installed
- Access to the backend API (assumed to be available)
- Understanding of Next.js 16+ App Router
- Better Auth integration knowledge

## 1. Project Setup

### 1.1 Initialize Next.js Project

```bash
# Create a new Next.js project
npx create-next-app@latest frontend --typescript --tailwind --eslint --app --src-dir --import-alias "@/"

cd frontend
```

### 1.2 Install Required Dependencies

```bash
npm install better-auth @better-auth/react
npm install react-query@^3.39.0 @tanstack/react-query  # For data fetching and caching
npm install @hookform/resolvers zod  # For form validation
npm install lucide-react  # For icons (optional)
npm install clsx tailwind-merge  # For class management (optional)
```

### 1.3 Environment Variables

Create a `.env.local` file in the frontend directory:

```bash
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api/v1
NEXT_PUBLIC_BETTER_AUTH_URL=http://localhost:8000
```

## 2. Authentication Setup

### 2.1 Better Auth Configuration

Create a file `src/lib/auth.ts` to initialize the Better Auth client:

```typescript
import { createAuthClient } from "better-auth/client";
import { reactHooks } from "@better-auth/react";

export const authClient = createAuthClient({
  baseURL: process.env.NEXT_PUBLIC_BETTER_AUTH_URL || "http://localhost:8000",
  plugins: [] // Add JWT plugin if needed
});

export const { useSession, signIn, signOut } = reactHooks(authClient);
```

### 2.2 Authentication Context

Create `src/context/auth-context.tsx` to manage authentication state:

```tsx
'use client';

import React, { createContext, useContext, useEffect, useState, ReactNode } from 'react';
import { useSession } from '@/lib/auth';
import { User } from '@/types'; // Define this type

interface AuthContextType {
  user: User | null;
  token: string | null;
  loading: boolean;
  isAuthenticated: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  signup: (email: string, password: string, firstName?: string, lastName?: string) => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider = ({ children }: { children: ReactNode }) => {
  const { data: session, isLoading } = useSession();
  const [token, setToken] = useState<string | null>(null);

  useEffect(() => {
    // Load token from storage
    const storedToken = localStorage.getItem('access_token');
    if (storedToken) {
      setToken(storedToken);
    }
  }, []);

  const login = async (email: string, password: string) => {
    // Implementation for login with API call
    // Store JWT token
  };

  const logout = async () => {
    // Implementation for logout
    // Clear JWT token from storage
  };

  const signup = async (email: string, password: string, firstName?: string, lastName?: string) => {
    // Implementation for signup
    // Store JWT token
  };

  const value: AuthContextType = {
    user: session?.user || null,
    token,
    loading: isLoading,
    isAuthenticated: !!session?.user,
    login,
    logout,
    signup
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
```

## 3. API Client Implementation

Create `src/lib/api.ts` to handle API requests:

```typescript
import { authClient } from './auth';

// Base API client with JWT handling
const apiClient = {
  get: async (url: string) => {
    const token = localStorage.getItem('access_token');
    const response = await fetch(`${process.env.NEXT_PUBLIC_API_BASE_URL}${url}`, {
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`,
      },
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    return response.json();
  },

  post: async (url: string, data: any) => {
    const token = localStorage.getItem('access_token');
    const response = await fetch(`${process.env.NEXT_PUBLIC_API_BASE_URL}${url}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`,
      },
      body: JSON.stringify(data),
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    return response.json();
  },

  put: async (url: string, data: any) => {
    const token = localStorage.getItem('access_token');
    const response = await fetch(`${process.env.NEXT_PUBLIC_API_BASE_URL}${url}`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`,
      },
      body: JSON.stringify(data),
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    return response.json();
  },

  patch: async (url: string, data: any) => {
    const token = localStorage.getItem('access_token');
    const response = await fetch(`${process.env.NEXT_PUBLIC_API_BASE_URL}${url}`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`,
      },
      body: JSON.stringify(data),
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    return response.json();
  },

  delete: async (url: string) => {
    const token = localStorage.getItem('access_token');
    const response = await fetch(`${process.env.NEXT_PUBLIC_API_BASE_URL}${url}`, {
      method: 'DELETE',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`,
      },
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    return response; // No content for DELETE
  }
};

export default apiClient;
```

## 4. Protected Route Component

Create `src/components/auth/ProtectedRoute.tsx`:

```tsx
'use client';

import React, { ReactNode } from 'react';
import { useAuth } from '@/context/auth-context';
import { useRouter } from 'next/navigation';
import { useEffect } from 'react';

interface ProtectedRouteProps {
  children: ReactNode;
  redirectTo?: string;
}

const ProtectedRoute = ({
  children,
  redirectTo = '/sign-in'
}: ProtectedRouteProps) => {
  const { isAuthenticated, loading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!loading && !isAuthenticated) {
      router.push(redirectTo);
    }
  }, [isAuthenticated, loading, router, redirectTo]);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return null; // Or a loading spinner while redirecting
  }

  return <>{children}</>;
};

export default ProtectedRoute;
```

## 5. Task Components Implementation

### 5.1 Task List Component

Create `src/components/tasks/TaskList.tsx`:

```tsx
'use client';

import React from 'react';
import TaskItem from './TaskItem';
import { Task } from '@/types'; // Define this type

interface TaskListProps {
  tasks: Task[];
  onToggleComplete?: (task: Task) => void;
  onDelete?: (taskId: string) => void;
  onUpdate?: (task: Task) => void;
}

const TaskList = ({ tasks, onToggleComplete, onDelete, onUpdate }: TaskListProps) => {
  if (tasks.length === 0) {
    return (
      <div className="text-center py-10">
        <p className="text-gray-500">No tasks yet. Create your first task!</p>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {tasks.map((task) => (
        <TaskItem
          key={task.id}
          task={task}
          onToggleComplete={onToggleComplete}
          onDelete={onDelete}
          onUpdate={onUpdate}
        />
      ))}
    </div>
  );
};

export default TaskList;
```

### 5.2 Task Item Component

Create `src/components/tasks/TaskItem.tsx`:

```tsx
'use client';

import React, { useState } from 'react';
import { Task } from '@/types'; // Define this type
import apiClient from '@/lib/api';

interface TaskItemProps {
  task: Task;
  onToggleComplete?: (task: Task) => void;
  onDelete?: (taskId: string) => void;
  onUpdate?: (task: Task) => void;
}

const TaskItem = ({ task, onToggleComplete, onDelete, onUpdate }: TaskItemProps) => {
  const [isEditing, setIsEditing] = useState(false);
  const [editedTitle, setEditedTitle] = useState(task.title);
  const [editedDescription, setEditedDescription] = useState(task.description || '');

  const handleToggleComplete = async () => {
    try {
      const updatedTask = await apiClient.patch(`/tasks/${task.id}`, {
        completed: !task.completed
      });
      onToggleComplete?.(updatedTask);
    } catch (error) {
      console.error('Error toggling task completion:', error);
    }
  };

  const handleSaveEdit = async () => {
    try {
      const updatedTask = await apiClient.put(`/tasks/${task.id}`, {
        title: editedTitle,
        description: editedDescription,
        completed: task.completed
      });
      onUpdate?.(updatedTask);
      setIsEditing(false);
    } catch (error) {
      console.error('Error updating task:', error);
    }
  };

  const handleDelete = async () => {
    if (window.confirm('Are you sure you want to delete this task?')) {
      try {
        await apiClient.delete(`/tasks/${task.id}`);
        onDelete?.(task.id);
      } catch (error) {
        console.error('Error deleting task:', error);
      }
    }
  };

  return (
    <div className={`border rounded-lg p-4 ${task.completed ? 'bg-green-50' : 'bg-white'}`}>
      {isEditing ? (
        <div className="space-y-3">
          <input
            type="text"
            value={editedTitle}
            onChange={(e) => setEditedTitle(e.target.value)}
            className="w-full border rounded px-3 py-2"
            autoFocus
          />
          <textarea
            value={editedDescription}
            onChange={(e) => setEditedDescription(e.target.value)}
            className="w-full border rounded px-3 py-2"
            rows={3}
          />
          <div className="flex space-x-2">
            <button
              onClick={handleSaveEdit}
              className="bg-blue-500 text-white px-4 py-2 rounded"
            >
              Save
            </button>
            <button
              onClick={() => {
                setIsEditing(false);
                setEditedTitle(task.title);
                setEditedDescription(task.description || '');
              }}
              className="bg-gray-300 px-4 py-2 rounded"
            >
              Cancel
            </button>
          </div>
        </div>
      ) : (
        <div className="flex items-start space-x-3">
          <input
            type="checkbox"
            checked={task.completed}
            onChange={handleToggleComplete}
            className="mt-1 h-5 w-5 rounded border-gray-300 text-blue-600 focus:ring-blue-500"
          />
          <div className="flex-1 min-w-0">
            <h3 className={`text-lg font-medium ${task.completed ? 'line-through text-gray-500' : 'text-gray-900'}`}>
              {task.title}
            </h3>
            {task.description && (
              <p className={`mt-1 text-sm ${task.completed ? 'line-through text-gray-500' : 'text-gray-500'}`}>
                {task.description}
              </p>
            )}
            <p className="mt-1 text-xs text-gray-400">
              Created: {new Date(task.createdAt).toLocaleDateString()}
            </p>
          </div>
          <div className="flex space-x-2">
            <button
              onClick={() => setIsEditing(true)}
              className="text-blue-500 hover:text-blue-700"
            >
              Edit
            </button>
            <button
              onClick={handleDelete}
              className="text-red-500 hover:text-red-700"
            >
              Delete
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default TaskItem;
```

## 6. Page Structure

### 6.1 Dashboard Page

Create `src/app/dashboard/page.tsx`:

```tsx
'use client';

import React, { useState, useEffect } from 'react';
import { useAuth } from '@/context/auth-context';
import ProtectedRoute from '@/components/auth/ProtectedRoute';
import TaskList from '@/components/tasks/TaskList';
import TaskForm from '@/components/tasks/TaskForm';
import apiClient from '@/lib/api';
import { Task } from '@/types'; // Define this type

const DashboardPage = () => {
  const { user } = useAuth();
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);

  useEffect(() => {
    fetchTasks();
  }, []);

  const fetchTasks = async () => {
    try {
      const data = await apiClient.get('/tasks');
      setTasks(data);
    } catch (error) {
      console.error('Error fetching tasks:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateTask = async (taskData: { title: string; description?: string }) => {
    try {
      const newTask = await apiClient.post('/tasks', taskData);
      setTasks([...tasks, newTask]);
      setShowForm(false);
    } catch (error) {
      console.error('Error creating task:', error);
    }
  };

  const handleUpdateTask = (updatedTask: Task) => {
    setTasks(tasks.map(task => task.id === updatedTask.id ? updatedTask : task));
  };

  const handleDeleteTask = (taskId: string) => {
    setTasks(tasks.filter(task => task.id !== taskId));
  };

  const handleToggleComplete = async (task: Task) => {
    try {
      const updatedTask = await apiClient.patch(`/tasks/${task.id}/complete`, {
        completed: !task.completed
      });
      setTasks(tasks.map(t => t.id === task.id ? updatedTask : t));
    } catch (error) {
      console.error('Error toggling task:', error);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  return (
    <ProtectedRoute>
      <div className="min-h-screen bg-gray-50 py-8">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="bg-white shadow overflow-hidden sm:rounded-lg">
            <div className="px-4 py-5 sm:px-6 border-b border-gray-200">
              <div className="flex justify-between items-center">
                <div>
                  <h2 className="text-xl leading-6 font-medium text-gray-900">
                    Welcome, {user?.email || 'User'}!
                  </h2>
                  <p className="mt-1 text-sm text-gray-500">
                    Your personal task dashboard
                  </p>
                </div>
                <button
                  onClick={() => setShowForm(!showForm)}
                  className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                >
                  {showForm ? 'Cancel' : 'Add New Task'}
                </button>
              </div>
            </div>

            {showForm && (
              <div className="px-4 py-5 sm:p-6 border-b border-gray-200">
                <TaskForm onSubmit={handleCreateTask} onCancel={() => setShowForm(false)} />
              </div>
            )}

            <div className="px-4 py-5 sm:p-6">
              <h3 className="text-lg leading-6 font-medium text-gray-900 mb-4">
                Your Tasks
              </h3>
              <TaskList
                tasks={tasks}
                onToggleComplete={handleToggleComplete}
                onDelete={handleDeleteTask}
                onUpdate={handleUpdateTask}
              />
            </div>
          </div>
        </div>
      </div>
    </ProtectedRoute>
  );
};

export default DashboardPage;
```

## 7. Running the Application

### 7.1 Development Server
```bash
cd frontend
npm run dev
```

The application will be available at `http://localhost:3000`.

### 7.2 Building for Production
```bash
npm run build
npm run start
```

## 8. Testing the Application

### 8.1 Manual Testing Checklist
- [ ] User can sign up with valid credentials
- [ ] User can log in with valid credentials
- [ ] After login, user is redirected to dashboard
- [ ] User can create new tasks
- [ ] User can view their own tasks
- [ ] User can mark tasks as complete/incomplete
- [ ] User can edit existing tasks
- [ ] User can delete tasks
- [ ] Unauthorized users are redirected to sign-in
- [ ] JWT token is properly attached to API requests
- [ ] Proper error messages are shown for invalid inputs
- [ ] Responsive design works on different screen sizes

### 8.2 API Testing
- Test all API endpoints with the frontend client
- Verify authentication headers are sent correctly
- Check error handling for different scenarios
- Validate that users can only access their own tasks