# Chat Interface Documentation

## Overview

The chat interface provides a natural language interface for managing tasks through AI-powered conversations. Users can create, read, update, and delete tasks simply by chatting with the AI assistant.

## Features

### Core Functionality
- **Natural Language Task Management**: Create, list, complete, update, and delete tasks through chat
- **Multi-Turn Conversations**: Context is maintained across messages for follow-up requests
- **Tool Call Transparency**: See exactly what tools the AI agent is invoking
- **Conversation Persistence**: Chat history survives page refreshes
- **Authentication Required**: All chat interactions require user authentication

### User Interface Components

#### MessageList (`components/chat/MessageList.tsx`)
- Scrollable viewport for all messages
- Auto-scrolls to latest message
- Loading indicator during message processing
- Welcome message for new conversations

#### MessageBubble (`components/chat/MessageBubble.tsx`)
- User messages: right-aligned, blue background
- Assistant messages: left-aligned, gray background
- Timestamp display
- Responsive width (max 70%)
- Whitespace preservation for formatted text

#### ChatInput (`components/chat/ChatInput.tsx`)
- Text input with 5000 character limit
- Real-time character counter
- Send button with loading states
- Enter key to submit
- Input validation (no empty messages)
- Auto-focus on page load
- Full accessibility support (ARIA labels)

#### ToolCallCard (`components/chat/ToolCallCard.tsx`)
- Displays tool invocations
- Expandable to show parameters and results
- Success/failure status indicators
- Tool call ID for debugging

#### ErrorMessage (`components/chat/ErrorMessage.tsx`)
- User-friendly error messages
- Retry button for recoverable errors
- Auto-dismiss on new message
- Clear visual indication (red styling)

## Architecture

### Technology Stack
- **Vercel AI SDK** (`ai` package): Chat state management
- **Next.js 16+** App Router: React Server Components
- **React 19.2.3**: UI library
- **TypeScript 5.x**: Type safety
- **Tailwind CSS 4**: Styling

### Data Flow

```
User Input
  ↓
ChatInput component
  ↓
useChat hook (Vercel AI SDK)
  ↓
POST /api/chat/proxy (Next.js API route)
  ↓
JWT Validation → Extract user_id
  ↓
POST /api/{user_id}/chat (FastAPI backend)
  ↓
AI Agent Processing (OpenAI + MCP Tools)
  ↓
Response with tool_calls
  ↓
useChat onFinish callback
  ↓
saveConversationId (localStorage)
  ↓
MessageList renders new messages
```

### State Management

#### useChat Hook (Vercel AI SDK)
- **messages**: Array of chat messages
- **input**: Current input field value
- **isLoading**: Loading state during API call
- **error**: Error object if request fails
- **handleInputChange**: Updates input value
- **handleSubmit**: Sends message to API

#### useChatPersistence Hook (Custom)
- **conversationId**: Current conversation ID from localStorage
- **saveConversationId**: Saves conversation ID to localStorage
- **clearConversationId**: Removes conversation ID from localStorage

### Authentication

The chat interface requires JWT authentication:
1. User must be logged in via Better Auth
2. JWT token stored in localStorage (`auth-token`)
3. API route proxy validates token server-side
4. Token passed to FastAPI backend via Authorization header

### API Integration

#### Frontend API Route Proxy
**Endpoint**: `POST /api/chat/proxy`

**Request Flow**:
1. Receives request from useChat hook
2. Extracts JWT from Authorization header or cookie
3. Decodes JWT to extract user_id
4. Parses request body (messages, conversation_id)
5. Calls FastAPI backend with 30s timeout
6. Returns response to useChat hook

**Error Handling**:
- 401: Authentication required
- 400: Invalid request
- 429: Rate limit exceeded
- 500/503: Server errors
- Timeout: 30 second limit

#### Backend Contract
**Endpoint**: `POST /api/{user_id}/chat`

**Request**:
```json
{
  "message": "Show me my tasks",
  "conversation_id": null
}
```

**Response**:
```json
{
  "response": "Here are your tasks: ...",
  "conversation_id": "uuid",
  "tool_calls": [...]
}
```

## Usage Examples

### Starting a Conversation
```
User: "Show me my tasks"
Assistant: "Here are your current tasks: ..."
```

### Creating a Task
```
User: "Add a task: Buy groceries"
Assistant: "Task created successfully: Buy groceries"
```

### Completing a Task
```
User: "Mark the first task as complete"
Assistant: "Task 'Buy groceries' marked as complete"
```

### Deleting a Task
```
User: "Delete the completed task"
Assistant: "Task deleted successfully"
```

### Multi-Turn Conversation
```
User: "Show me my incomplete tasks"
Assistant: "Here are your incomplete tasks: 1. Write report, 2. Call client"
User: "Complete the first one"
Assistant: "Task 'Write report' marked as complete"
```

## Setup and Installation

### Prerequisites
- Node.js 20+
- npm or yarn
- Backend server running on port 8000
- Valid JWT token (user logged in)

### Environment Variables
```bash
# .env.local
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
```

### Installation
```bash
cd frontend
npm install
```

### Development
```bash
npm run dev
```

### Build for Production
```bash
npm run build
npm start
```

## Troubleshooting

### Issue: Messages not appearing
**Solutions**:
1. Check browser console for errors
2. Verify backend is running at `http://localhost:8000`
3. Test backend directly with curl
4. Check Network tab in DevTools for failed requests
5. Verify JWT token exists in localStorage

### Issue: "Module not found: ai"
**Solution**: Run `npm install ai` in the frontend directory

### Issue: JWT extraction fails
**Solution**:
1. Check that you're logged in
2. Verify JWT token in localStorage (`auth-token`)
3. Check Better Auth configuration
4. Ensure API route proxy token extraction is correct

### Issue: CORS errors when calling backend
**Solution**:
1. Ensure FastAPI backend CORS middleware allows `http://localhost:3000`
2. Check `backend/src/main.py` CORS configuration

### Issue: conversation_id not persisting
**Solution**:
1. Check localStorage in DevTools → Application → Local Storage
2. Verify `saveConversationId` is being called
3. Check for browser privacy settings blocking localStorage

### Issue: Input field losing focus
**Solution**:
- This is expected behavior during message sending
- Focus should return after message is sent

### Issue: Tool calls not displaying
**Solutions**:
1. Verify backend is returning tool_calls in response
2. Check Network tab for API response structure
3. Ensure ToolCallCard components are rendering

## Testing

### Manual Testing Checklist

#### Basic Functionality
- [ ] Page loads without errors
- [ ] Input field is auto-focused
- [ ] Can type and send message
- [ ] Message appears in chat
- [ ] Response appears after processing
- [ ] Loading indicator shows during processing
- [ ] Tool calls display (if applicable)

#### Authentication
- [ ] Redirected to login if not authenticated
- [ ] Can access chat after login
- [ ] JWT token sent with requests

#### Conversation Persistence
- [ ] conversation_id saved to localStorage
- [ ] Messages persist across page refresh
- [ ] Context maintained across messages

#### Error Handling
- [ ] Network error displays user-friendly message
- [ ] Retry button works
- [ ] Error dismissed on new message
- [ ] Different error types show appropriate messages

#### Responsive Design
- [ ] Works on mobile (< 640px)
- [ ] Works on tablet (640px - 1024px)
- [ ] Works on desktop (> 1024px)

#### Accessibility
- [ ] Keyboard navigation works
- [ ] Screen reader announces ARIA labels
- [ ] Focus management is correct
- [ ] Color contrast meets WCAG standards

## Performance Considerations

### Message Rendering
- Only renders visible messages (virtualization not needed for typical conversations)
- Auto-scroll uses native scrollIntoView for smooth scrolling

### API Requests
- 30-second timeout prevents hanging requests
- Duplicate submission prevention protects against double-clicks
- Loading states prevent concurrent requests

### localStorage Usage
- Only stores conversation_id (minimal storage)
- No sensitive data in localStorage (only reference ID)

## Security Considerations

### JWT Handling
- JWT validated server-side in API route proxy
- Token extracted server-side from cookie/header
- Token passed to backend via Authorization header
- No client-side token verification (trust backend)

### Input Validation
- 5000 character limit prevents abuse
- Empty message validation
- Server-side validation in backend

### XSS Prevention
- React escapes HTML by default
- No dangerouslySetInnerHTML used
- Tool call parameters displayed in <pre> tags

### CSRF Protection
- Relies on SameSite cookie policy
- Better Auth manages session tokens
- API route proxy validates server-side

## Future Enhancements

### Potential Improvements
1. **Streaming Responses**: Real-time streaming of AI responses
2. **Message Editing**: Edit sent messages before processing
3. **Message Reactions**: Add emoji reactions to messages
4. **Conversation History**: Browse past conversations
5. **Export Chat**: Export conversation as text or PDF
6. **Voice Input**: Speech-to-text for mobile
7. **Dark Mode**: Theme toggle support
8. **PWA Support**: Offline capabilities
9. **Message Search**: Search within conversation
10. **File Attachments**: Attach files to messages

## Dependencies

### Runtime Dependencies
- `ai`: Vercel AI SDK for chat state management
- `next`: Next.js framework
- `react`: React library
- `react-dom`: React DOM rendering

### Development Dependencies
- `typescript`: TypeScript compiler
- `@types/react`: React type definitions
- `@types/node`: Node.js type definitions
- `tailwindcss`: CSS framework
- `eslint`: Code linting

## Related Documentation

- [Vercel AI SDK Docs](https://ai-sdk.dev)
- [Next.js App Router Docs](https://nextjs.org/docs/app)
- [Backend API Contract](../../../../specs/005-ai-agent-chat/contracts/chat-api.yaml)
- [Implementation Plan](../../../../specs/006-chatkit-frontend/plan.md)
- [Quick Start Guide](../../../../specs/006-chatkit-frontend/quickstart.md)

## Support

For issues or questions:
1. Check this documentation
2. Review troubleshooting section
3. Check browser console for errors
4. Check backend logs
5. Review API contract for integration details

---

**Last Updated**: 2026-02-08
**Version**: 1.0.0
**Status**: Production Ready ✅
