// MessageList component
// Displays chat messages in a scrollable viewport
// Based on specs/006-chatkit-frontend/plan.md component architecture

'use client';

import { ChatMessage } from '@/lib/chat';
import { MessageBubble } from './MessageBubble';
import { ToolCallCard } from './ToolCallCard';
import { useEffect, useRef } from 'react';

interface MessageListProps {
  messages: ChatMessage[];
  isLoading?: boolean;
}

/**
 * MessageList component
 *
 * Displays all chat messages in chronological order with:
 * - Scrollable viewport
 * - Auto-scroll to latest message
 * - Loading indicator during message processing
 * - Tool calls displayed below each message
 */
export function MessageList({ messages, isLoading }: MessageListProps) {
  const scrollRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, isLoading]);

  return (
    <div
      ref={scrollRef}
      className="flex-1 overflow-y-auto p-4 space-y-4 scroll-smooth"
    >
      {messages.length === 0 && !isLoading && (
        <div className="flex items-center justify-center h-full text-gray-500">
          <div className="text-center">
            <p className="text-lg font-medium">Welcome to Task Assistant</p>
            <p className="text-sm mt-2">
              Ask me to manage your tasks naturally. For example:
            </p>
            <ul className="text-sm mt-2 space-y-1 text-left inline-block">
              <li>"Show me my tasks"</li>
              <li>"Add a task: Buy groceries"</li>
              <li>"Complete the first task"</li>
            </ul>
          </div>
        </div>
      )}

      {messages.map((message) => (
        <div key={message.id}>
          <MessageBubble message={message} />

          {message.tool_calls && message.tool_calls.length > 0 && (
            <div className="ml-4 mt-2 space-y-2">
              {message.tool_calls.map((toolCall) => (
                <ToolCallCard
                  key={toolCall.tool_call_id}
                  toolCall={toolCall}
                />
              ))}
            </div>
          )}
        </div>
      ))}

      {isLoading && (
        <div className="text-center text-gray-500 py-4">
          <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-gray-900"></div>
          <p className="text-sm mt-2">Thinking...</p>
        </div>
      )}
    </div>
  );
}
