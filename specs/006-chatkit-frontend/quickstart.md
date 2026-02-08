# Quick Start Guide: ChatKit Frontend Implementation

**Feature**: ChatKit Frontend for Todo AI Chatbot
**Date**: 2026-02-08
**Audience**: Developers implementing the chat interface
**Prerequisites**: Feature 001 (Auth) and Feature 005 (Backend) complete

## Overview

This guide provides step-by-step instructions for implementing the chat interface using Vercel AI SDK and custom Tailwind CSS components.

## Prerequisites Check

Before starting, verify:

- [ ] **Backend is running**: `cd backend && python -m uvicorn src.main:app --reload`
  - Should be accessible at `http://localhost:8000`
  - Test with: `curl http://localhost:8000/api/health`

- [ ] **Frontend dependencies installed**: `cd frontend && npm install`
  - Next.js 16.1.6 installed
  - React 19.2.3 installed
  - Tailwind CSS 4 installed

- [ ] **Authentication working**: Log in at `http://localhost:3000`
  - Better Auth configured
  - JWT tokens available

## Step 1: Install Vercel AI SDK

```bash
cd frontend
npm install ai
```

**Verify**: Check `package.json` includes `"ai": "^latest"` or similar version.

---

## Step 2: Create Chat Page

Create the main chat page at `app/chat/page.tsx`:

```typescript
// app/chat/page.tsx
'use client';

import { ChatContainer } from '@/components/chat/ChatContainer';

export default function ChatPage() {
  return (
    <div className="min-h-screen bg-gray-50">
      <ChatContainer />
    </div>
  );
}
```

**Test**: Navigate to `http://localhost:3000/chat` - should show empty page (ChatContainer not created yet).

---

## Step 3: Create Chat Components

### 3.1 MessageList Component

Create `components/chat/MessageList.tsx`:

```typescript
// components/chat/MessageList.tsx
'use client';

import { ChatMessage } from '@/lib/chat';
import { MessageBubble } from './MessageBubble';
import { ToolCallCard } from './ToolCallCard';

interface MessageListProps {
  messages: ChatMessage[];
  isLoading?: boolean;
}

export function MessageList({ messages, isLoading }: MessageListProps) {
  return (
    <div className="flex-1 overflow-y-auto p-4 space-y-4">
      {messages.map((message) => (
        <div key={message.id}>
          <MessageBubble message={message} />
          {message.tool_calls && message.tool_calls.length > 0 && (
            <div className="ml-4 mt-2 space-y-2">
              {message.tool_calls.map((toolCall) => (
                <ToolCallCard key={toolCall.tool_call_id} toolCall={toolCall} />
              ))}
            </div>
          )}
        </div>
      ))}
      {isLoading && (
        <div className="text-center text-gray-500">
          <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-gray-900"></div>
        </div>
      )}
    </div>
  );
}
```

### 3.2 MessageBubble Component

Create `components/chat/MessageBubble.tsx`:

```typescript
// components/chat/MessageBubble.tsx
'use client';

import { ChatMessage } from '@/lib/chat';

interface MessageBubbleProps {
  message: ChatMessage;
}

export function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === 'user';

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div
        className={`max-w-[70%] rounded-lg px-4 py-2 ${
          isUser
            ? 'bg-blue-600 text-white'
            : 'bg-gray-200 text-gray-900'
        }`}
      >
        <p className="text-sm whitespace-pre-wrap">{message.content}</p>
      </div>
    </div>
  );
}
```

### 3.3 ChatInput Component

Create `components/chat/ChatInput.tsx`:

```typescript
// components/chat/ChatInput.tsx
'use client';

import { useState, FormEvent } from 'react';

interface ChatInputProps {
  input: string;
  isLoading: boolean;
  isSending: boolean;
  onInputChange: (value: string) => void;
  onSendMessage: () => void;
}

export function ChatInput({
  input,
  isLoading,
  isSending,
  onInputChange,
  onSendMessage,
}: ChatInputProps) {
  const handleSubmit = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    if (input.trim() && !isLoading && !isSending) {
      onSendMessage();
    }
  };

  return (
    <form onSubmit={handleSubmit} className="border-t p-4 bg-white">
      <div className="flex gap-2">
        <input
          type="text"
          value={input}
          onChange={(e) => onInputChange(e.target.value)}
          placeholder="Type your message..."
          disabled={isLoading || isSending}
          className="flex-1 px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100"
          maxLength={5000}
        />
        <button
          type="submit"
          disabled={isLoading || isSending || !input.trim()}
          className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
        >
          {isLoading || isSending ? 'Sending...' : 'Send'}
        </button>
      </div>
    </form>
  );
}
```

### 3.4 ToolCallCard Component

Create `components/chat/ToolCallCard.tsx`:

```typescript
// components/chat/ToolCallCard.tsx
'use client';

import { useState } from 'react';
import { ToolCallInfo } from '@/lib/chat';

interface ToolCallCardProps {
  toolCall: ToolCallInfo;
}

export function ToolCallCard({ toolCall }: ToolCallCardProps) {
  const [isExpanded, setIsExpanded] = useState(false);

  return (
    <div className="bg-gray-100 rounded-lg p-3 text-sm">
      <button
        onClick={() => setIsExpanded(!isExpanded)}
        className="flex items-center gap-2 font-semibold text-gray-700 hover:text-gray-900"
      >
        <span>🔧</span>
        <span>Tool: {toolCall.tool_name}</span>
        <span className="text-gray-400">{isExpanded ? '▼' : '▶'}</span>
      </button>
      {isExpanded && (
        <div className="mt-2 space-y-1 text-xs text-gray-600">
          <div>
            <strong>Parameters:</strong>
            <pre className="mt-1 p-2 bg-white rounded overflow-x-auto">
              {JSON.stringify(toolCall.parameters, null, 2)}
            </pre>
          </div>
          <div>
            <strong>Result:</strong>
            <pre className="mt-1 p-2 bg-white rounded overflow-x-auto">
              {JSON.stringify(toolCall.result, null, 2)}
            </pre>
          </div>
        </div>
      )}
    </div>
  );
}
```

### 3.5 ChatContainer Component

Create `components/chat/ChatContainer.tsx`:

```typescript
// components/chat/ChatContainer.tsx
'use client';

import { useChat } from 'ai/react';
import { useChatPersistence } from '@/hooks/use-chat-persistence';
import { MessageList } from './MessageList';
import { ChatInput } from './ChatInput';

export function ChatContainer() {
  const { conversationId, saveConversationId } = useChatPersistence();

  const { messages, input, handleInputChange, handleSubmit, isLoading, error } =
    useChat({
      api: '/api/chat/proxy',
      body: {
        conversation_id: conversationId,
      },
      onFinish: (message) => {
        // Extract conversation_id from response
        const response = message.responses?.[0] as any;
        if (response?.conversation_id) {
          saveConversationId(response.conversation_id);
        }
      },
    });

  return (
    <div className="flex flex-col h-screen max-w-4xl mx-auto border-x bg-white">
      <header className="border-b px-6 py-4">
        <h1 className="text-2xl font-bold text-gray-900">Task Assistant</h1>
        <p className="text-sm text-gray-600">Manage your tasks with AI</p>
      </header>

      <MessageList messages={messages} isLoading={isLoading} />

      {error && (
        <div className="mx-4 mb-2 p-3 bg-red-50 border border-red-200 rounded-lg text-red-700">
          {error.message}
        </div>
      )}

      <ChatInput
        input={input}
        isLoading={isLoading}
        isSending={false}
        onInputChange={handleInputChange}
        onSendMessage={handleSubmit}
      />
    </div>
  );
}
```

---

## Step 4: Create Type Definitions

Create `lib/chat.ts`:

```typescript
// lib/chat.ts
export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  createdAt?: Date;
  tool_calls?: ToolCallInfo[];
}

export interface ToolCallInfo {
  tool_call_id: string;
  tool_name: string;
  parameters: Record<string, unknown>;
  result: unknown;
}
```

---

## Step 5: Create Persistence Hook

Create `hooks/use-chat-persistence.ts`:

```typescript
// hooks/use-chat-persistence.ts
'use client';

import { useState, useEffect } from 'react';

export function useChatPersistence() {
  const [conversationId, setConversationId] = useState<string | null>(() => {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('chat_conversation_id');
    }
    return null;
  });

  const saveConversationId = (id: string) => {
    setConversationId(id);
    localStorage.setItem('chat_conversation_id', id);
  };

  const clearConversationId = () => {
    setConversationId(null);
    localStorage.removeItem('chat_conversation_id');
  };

  return { conversationId, saveConversationId, clearConversationId };
}
```

---

## Step 6: Create API Route Proxy

Create `app/api/chat/proxy/route.ts`:

```typescript
// app/api/chat/proxy/route.ts
import { NextRequest, NextResponse } from 'next/server';

export async function POST(request: NextRequest) {
  try {
    // 1. Extract JWT from request (cookie or header)
    const cookieHeader = request.headers.get('cookie');
    const authHeader = request.headers.get('authorization');

    let token: string | null = null;

    if (authHeader?.startsWith('Bearer ')) {
      token = authHeader.substring(7);
    } else if (cookieHeader) {
      // Extract JWT from cookie (Better Auth session token)
      const cookies = cookieHeader.split(';').map((c) => c.trim());
      const sessionCookie = cookies.find((c) => c.startsWith('session_token='));
      if (sessionCookie) {
        token = sessionCookie.split('=')[1];
      }
    }

    if (!token) {
      return NextResponse.json(
        { detail: 'Authentication required' },
        { status: 401 }
      );
    }

    // 2. Decode JWT to extract user_id
    // NOTE: You'll need to implement JWT decoding or use Better Auth's getSession()
    // For now, this is a placeholder - adjust based on your Better Auth setup
    let userId: string;
    try {
      // TODO: Implement JWT decoding with Better Auth
      // const session = await getSession(request);
      // userId = session.user.id;
      userId = 'placeholder-user-id'; // Replace with actual extraction
    } catch (error) {
      return NextResponse.json(
        { detail: 'Invalid token' },
        { status: 401 }
      );
    }

    // 3. Parse request body
    const body = await request.json();
    const { message, conversation_id } = body;

    if (!message || typeof message !== 'string') {
      return NextResponse.json(
        { detail: 'Message is required' },
        { status: 400 }
      );
    }

    // 4. Call FastAPI backend
    const backendUrl = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';
    const response = await fetch(`${backendUrl}/api/${userId}/chat`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        message,
        conversation_id: conversation_id || null,
      }),
    });

    if (!response.ok) {
      const errorData = await response.json();
      return NextResponse.json(errorData, { status: response.status });
    }

    const data = await response.json();

    // 5. Return response to useChat hook
    return NextResponse.json({
      response: data.response,
      conversation_id: data.conversation_id,
      tool_calls: data.tool_calls || [],
    });
  } catch (error) {
    console.error('Chat proxy error:', error);
    return NextResponse.json(
      { detail: 'Internal server error' },
      { status: 500 }
    );
  }
}
```

**Important**: The JWT extraction logic in this route needs to be adapted based on your Better Auth configuration. Refer to your existing auth setup to correctly extract and validate JWT tokens.

---

## Step 7: Test the Integration

1. **Start the backend**:
   ```bash
   cd backend
   python -m uvicorn src.main:app --reload
   ```

2. **Start the frontend**:
   ```bash
   cd frontend
   npm run dev
   ```

3. **Navigate to chat page**:
   - Open `http://localhost:3000/chat`
   - Log in if prompted

4. **Send a test message**:
   - Type: "Show me my tasks"
   - Click Send
   - Verify: Response displays with task list

5. **Test conversation persistence**:
   - Send another message: "Add a task: Buy groceries"
   - Refresh the page
   - Send: "Show me my tasks"
   - Verify: Both messages appear in history

---

## Troubleshooting

### Issue: "Module not found: ai"

**Solution**: Run `npm install ai` in the frontend directory.

### Issue: "JWT extraction fails"

**Solution**: Check Better Auth configuration and adjust token extraction in `/api/chat/proxy/route.ts`. You may need to use `getSession()` from Better Auth.

### Issue: "CORS errors when calling backend"

**Solution**: Ensure FastAPI backend CORS middleware allows requests from `http://localhost:3000`. Check `backend/src/main.py` CORS configuration.

### Issue: "Messages not appearing"

**Solution**:
1. Check browser console for errors
2. Verify backend is running at `http://localhost:8000`
3. Test backend directly with curl
4. Check Network tab in DevTools for failed requests

### Issue: "conversation_id not persisting"

**Solution**:
1. Check localStorage in DevTools → Application → Local Storage
2. Verify `saveConversationId` is being called
3. Check for browser privacy settings blocking localStorage

---

## Next Steps

After completing the quick start:

1. **Implement P1 (MVP)**: Basic chat interface working ✅
2. **Add P2 features**: Conversation persistence (already implemented)
3. **Add P3 features**: Enhanced error handling
4. **Test**: Run through all acceptance scenarios in spec
5. **Deploy**: Build for production and test

---

## Resources

- **Vercel AI SDK Docs**: https://ai-sdk.dev
- **Vercel AI SDK useChat Hook**: https://ai-sdk.dev/reference/use-hooks/use-chat
- **Next.js App Router Docs**: https://nextjs.org/docs/app
- **Backend Contract**: `specs/005-ai-agent-chat/contracts/chat-api.yaml`

---

**Status**: ✅ COMPLETE - Quick start guide ready for implementation
