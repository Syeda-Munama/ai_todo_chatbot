# Research: Frontend Web Application for Todo Web App

## 1. Next.js 16+ App Router Patterns

### 1.1 Overview
Next.js App Router (app/) directory provides a new approach to building Next.js applications with better server components support, streaming, and nested layouts. This is the recommended approach for new projects.

### 1.2 Server vs Client Components for Authentication
- **Server Components**: Cannot access browser APIs like localStorage, ideal for initial data fetching
- **Client Components**: Can access browser APIs and user state, needed for authentication logic
- **Pattern**: Server components for initial data fetching, client components for auth state management

### 1.3 Protected Route Implementation
- Use React Context for authentication state
- Create a higher-order component or custom hook for protected routes
- Redirect to login page when user is not authenticated
- Check authentication status on initial page load and route changes

### 1.4 Folder Structure Patterns
- Use route groups for different app sections (e.g., (auth)/ for login pages)
- Organize components by feature or type
- Separate server and client components appropriately
- Use parallel routes or intercepting routes for modal dialogs

## 2. Better Auth Integration

### 2.1 Next.js App Router Integration
- Better Auth provides React hooks and components for authentication
- Use `@better-auth/react` for client-side integration
- Server actions can be used for protected API routes
- JWT tokens can be stored in cookies or localStorage

### 2.2 Authentication State Management
- Use React Context to manage authentication state globally
- Leverage Better Auth's session management
- Handle token expiration and refresh
- Maintain authentication state across page navigations

### 2.3 Token Storage Options
- **Cookies**: More secure, automatically sent with requests, can be HTTP-only
- **localStorage**: Client-side only, easier to access in client components
- **Hybrid**: Cookies for backend, localStorage for client state synchronization

### 2.4 Error Handling for Authentication
- Handle authentication errors gracefully
- Provide user-friendly error messages
- Implement retry mechanisms for failed authentication attempts
- Log out users when tokens are invalidated

## 3. API Client Layer Patterns

### 3.1 Centralized API Communication
- Create a centralized API client to handle all API calls
- Include request/response interceptors for common functionality
- Implement retry logic for failed requests
- Handle different HTTP status codes appropriately

### 3.2 JWT Token Injection
- Interceptor pattern to inject Authorization header automatically
- Check token validity before each request
- Handle token refresh when expired
- Include token in all authenticated requests

### 3.3 Error Handling Strategies
- Create error handling middleware for common errors
- Handle 401 (Unauthorized) by redirecting to login
- Handle 403 (Forbidden) with appropriate user messages
- Handle network errors with retry or user notification

### 3.4 Caching and Optimistic Updates
- Implement caching to reduce API calls
- Use optimistic updates for better user experience
- Handle errors that occur after optimistic updates
- Implement proper data invalidation strategies

## 4. Responsive UI Design Patterns

### 4.1 Tailwind CSS Responsive Patterns
- Use mobile-first approach with Tailwind's responsive prefixes
- Implement proper spacing and sizing across device sizes
- Use relative units (rem, em) for scalable designs
- Apply consistent breakpoints (sm, md, lg, xl, 2xl)

### 4.2 Task Management Interface Components
- Task cards for displaying individual tasks
- Forms for creating and editing tasks
- Toggle switches for completion status
- Action buttons for task operations (delete, edit, etc.)

### 4.3 Accessibility Best Practices
- Use proper semantic HTML elements
- Include appropriate ARIA labels and roles
- Ensure proper keyboard navigation
- Maintain good color contrast ratios

### 4.4 Mobile vs Desktop User Experience
- Condensed views on mobile devices
- Touch-friendly button sizes and spacing
- Collapsible sections for smaller screens
- Desktop-optimized for mouse and keyboard navigation

## 5. State Management Approaches

### 5.1 React Hooks vs External State Management
- Use React hooks (useState, useEffect, useContext) for local state
- Context API for global authentication state
- Consider external libraries like Zustand or Redux for complex state
- For API data, use libraries like React Query or SWR

### 5.2 Task Data Management
- Local state for form data and temporary UI states
- Global state for current user and authentication
- API caching layer for server data
- Optimistic updates for better UX

### 5.3 Performance Considerations
- Minimize re-renders with React.memo and useCallback
- Proper state colocation
- Debounce frequent updates
- Lazy loading for large lists

## 6. Implementation Approach

Based on the research, the recommended approach is to:

1. Use Next.js App Router with a hybrid of server and client components
2. Integrate Better Auth with client components for authentication state
3. Implement centralized API client with JWT token injection
4. Use Tailwind CSS with responsive design principles
5. Implement proper error handling and state management
6. Follow accessibility and performance best practices

This approach balances the need for server-side rendering with client-side interactivity required for authentication and task management.