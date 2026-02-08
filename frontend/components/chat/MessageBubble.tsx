// MessageBubble component
// Renders individual user and assistant messages with visual distinction
// Based on specs/006-chatkit-frontend/plan.md and FR-006

'use client';

import { ChatMessage } from '@/lib/chat';

interface MessageBubbleProps {
  message: ChatMessage;
}

/**
 * MessageBubble component
 *
 * Displays a single chat message with:
 * - Visual distinction between user (right-aligned, blue) and assistant (left-aligned, gray)
 * - Message content with whitespace preservation
 * - Timestamp display
 * - Responsive width (max 70% of container)
 */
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
        <p className="text-sm whitespace-pre-wrap break-words">
          {message.content}
        </p>
        {message.createdAt && (
          <p
            className={`text-xs mt-1 ${
              isUser ? 'text-blue-100' : 'text-gray-500'
            }`}
          >
            {formatTime(message.createdAt)}
          </p>
        )}
      </div>
    </div>
  );
}

/**
 * Format timestamp for display
 */
function formatTime(date: Date): string {
  return new Intl.DateTimeFormat('en-US', {
    hour: 'numeric',
    minute: 'numeric',
  }).format(date);
}
