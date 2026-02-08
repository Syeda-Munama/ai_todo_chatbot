# Data Model: Frontend Web Application for Todo Web App

## 1. Entity Models

### 1.1 User Interface
```typescript
interface User {
  id: string;              // UUID of the user
  email: string;           // User's email address
  firstName?: string;      // Optional first name
  lastName?: string;       // Optional last name
  createdAt: Date;         // Account creation timestamp
  updatedAt: Date;         // Last updated timestamp
  isActive: boolean;       // Whether the account is active
  emailVerified: boolean;  // Whether the email is verified
}
```

### 1.2 Task Interface
```typescript
interface Task {
  id: string;              // UUID of the task
  title: string;           // Task title (1-255 characters)
  description?: string;    // Optional task description (up to 1000 characters)
  completed: boolean;      // Whether the task is completed
  userId: string;          // ID of the user who owns the task
  createdAt: Date;         // Task creation timestamp
  updatedAt: Date;         // Last updated timestamp
}
```

### 1.3 AuthToken Interface
```typescript
interface AuthToken {
  token: string;           // JWT token string
  expiresIn: number;       // Expiration time in seconds
  tokenType: string;       // Type of token (usually "Bearer")
  user: User;              // Associated user data
}
```

### 1.4 API Request/Response Models

#### 1.4.1 Login Request
```typescript
interface LoginRequest {
  email: string;
  password: string;
}
```

#### 1.4.2 Login Response
```typescript
interface LoginResponse {
  user: User;
  access_token: string;
  token_type: string;
  expires_in: number;
}
```

#### 1.4.3 Task Creation Request
```typescript
interface CreateTaskRequest {
  title: string;
  description?: string;
}
```

#### 1.4.4 Task Update Request
```typescript
interface UpdateTaskRequest {
  title?: string;
  description?: string;
  completed?: boolean;
}
```

#### 1.4.5 Task Response
```typescript
interface TaskResponse extends Task {}
```

## 2. Validation Rules

### 2.1 Task Validation
- **Title**: Required, 1-255 characters
- **Description**: Optional, up to 1000 characters
- **Completed**: Boolean, defaults to false
- **Ownership**: Always belongs to authenticated user

### 2.2 User Validation
- **Email**: Required, valid email format, unique
- **First/Last Name**: Optional, up to 50 characters each
- **Active Status**: Boolean, defaults to true

### 2.3 Authentication Validation
- **Token**: Must be valid JWT from backend
- **Expiration**: Must not be expired when making requests
- **Storage**: Securely stored in browser (cookie or localStorage)

## 3. State Management Interfaces

### 3.1 Authentication State
```typescript
interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  loading: boolean;
  error: string | null;
}
```

### 3.2 Task State
```typescript
interface TaskState {
  tasks: Task[];
  loading: boolean;
  error: string | null;
  currentTask: Task | null;
}
```

### 3.3 API Client Configuration
```typescript
interface ApiConfig {
  baseUrl: string;         // Base URL for the API
  timeout: number;         // Request timeout in milliseconds
  defaultHeaders: object;  // Default headers to include with all requests
}
```

## 4. Component Props Interfaces

### 4.1 Protected Route Props
```typescript
interface ProtectedRouteProps {
  children: React.ReactNode;
  redirectTo?: string;
  fallback?: React.ReactNode;
}
```

### 4.2 Task List Props
```typescript
interface TaskListProps {
  tasks: Task[];
  onToggleComplete?: (task: Task) => void;
  onDelete?: (taskId: string) => void;
  onUpdate?: (task: Task) => void;
}
```

### 4.3 Task Form Props
```typescript
interface TaskFormProps {
  initialData?: Partial<Task>;
  onSubmit: (taskData: CreateTaskRequest | UpdateTaskRequest) => void;
  onCancel?: () => void;
  submitLabel: string;
}
```

## 5. API Service Interface

### 5.1 Task Service
```typescript
interface TaskService {
  getAll: () => Promise<TaskResponse[]>;
  getById: (id: string) => Promise<TaskResponse>;
  create: (data: CreateTaskRequest) => Promise<TaskResponse>;
  update: (id: string, data: UpdateTaskRequest) => Promise<TaskResponse>;
  toggleCompletion: (id: string) => Promise<TaskResponse>;
  delete: (id: string) => Promise<void>;
}
```

### 5.2 Auth Service
```typescript
interface AuthService {
  login: (credentials: LoginRequest) => Promise<LoginResponse>;
  logout: () => Promise<void>;
  signup: (userData: {email: string, password: string, firstName?: string, lastName?: string}) => Promise<LoginResponse>;
  getCurrentUser: () => Promise<User | null>;
  isAuthenticated: () => boolean;
}
```

## 6. UI Component Interfaces

### 6.1 Button Component
```typescript
type ButtonVariant = 'primary' | 'secondary' | 'danger' | 'outline';
type ButtonSize = 'sm' | 'md' | 'lg';

interface ButtonProps {
  children: React.ReactNode;
  variant?: ButtonVariant;
  size?: ButtonSize;
  disabled?: boolean;
  onClick?: () => void;
  className?: string;
  type?: 'button' | 'submit' | 'reset';
}
```

### 6.2 Input Component
```typescript
interface InputProps {
  label: string;
  name: string;
  type?: string;
  value: string;
  onChange: (value: string) => void;
  error?: string;
  required?: boolean;
  placeholder?: string;
}
```

## 7. Error Response Interface

### 7.1 API Error Response
```typescript
interface ApiErrorResponse {
  detail: string;          // Human-readable error message
  status?: number;         // HTTP status code
  errorType?: string;      // Type of error (e.g., "validation_error", "authentication_error")
}
```

This data model represents the frontend data structures needed for the todo application. The interfaces align with the backend API contracts and support the required functionality for user authentication and task management. The validation rules ensure data integrity on the frontend side, complementing the backend validation.