// ChatContainer component
// Orchestrates chat UI components and man
// ages chat state
// Based on specs/006-chatkit-frontend/plan.md component architecture

'use client';

import { useChat } from 'ai/react';
import { useChatPersistence } from '@/hooks/use-chat-persistence';
import { MessageList } from './MessageList';
import { ChatInput } from './ChatInput';
import { ErrorMessage } from './ErrorMessage';
import { useState } from 'react';

/**
 * ChatContainer component
 *
 * Main orchestration component that:
 * - Integrates Vercel AI SDK useChat hook (FR-001)
 * - Manages conversation_id persistence (FR-011, FR-012)
 * - Coordinates all chat UI components
 * - Handles loading and error states (FR-007, FR-008, FR-020)
 * - Prevents duplicate message submission (FR-030)
 * - Clears input after successful send (FR-029)
 */
export function ChatContainer() {
  const { conversationId, saveConversationId } = useChatPersistence();
  const [isSending, setIsSending] = useState(false);

  // Vercel AI SDK useChat hook (T022)
  const { messages, input, handleInputChange, handleSubmit, isLoading, error } =
    useChat({
      api: '/api/chat/proxy',
      // Include Authorization header from localStorage
      headers: {
        'Authorization': `Bearer ${typeof window !== 'undefined' ? localStorage.getItem('auth-token') || '' : ''}`,
      },
      // Pass conversation_id in request body (T024)
      body: {
        conversation_id: conversationId,
      },
      // Extract and save conversation_id from response (T026)
      onFinish: (_message, options) => {
        setIsSending(false);

        // Note: conversation_id extraction needs to be handled via response headers
        // or custom response parsing. For now, we'll rely on the backend to include
        // it in the message data or use a different mechanism.
        // This is a known limitation of the current SDK integration.
      },
      onError: (_error) => {
        setIsSending(false);
        console.error('Chat error:', _error);
      },
    });

  // Prevent duplicate message submission (T031)
  const handleSendMessage = () => {
    if (isSending || isLoading) {
      return;
    }

    setIsSending(true);
    handleSubmit();
  };

  // Handle error retry
  const handleRetry = () => {
    if (!isSending && !isLoading) {
      handleSendMessage();
    }
  };

  // Dismiss error when user sends new message (FR-023)
  const handleInputChangeWithDismiss = (value: string) => {
    // Create a synthetic event to pass to useChat's handleInputChange
    const syntheticEvent = {
      target: { value },
    } as React.ChangeEvent<HTMLInputElement>;

    handleInputChange(syntheticEvent);
    // Error will be automatically dismissed by useChat on new message
  };

  return (
    <div className="flex flex-col h-screen border-x bg-white">
      {/* Header */}
      <header className="border-b px-4 sm:px-6 py-4 bg-white sticky top-0 z-10">
        <h1 className="text-xl sm:text-2xl font-bold text-gray-900">Task Assistant</h1>
        <p className="text-xs sm:text-sm text-gray-600">Manage your tasks with AI</p>
      </header>

      {/* Message List with loading state */}
      <MessageList messages={messages as any} isLoading={isLoading && messages.length === 0} />

      {/* Error display */}
      {error && (
        <ErrorMessage
          error={error}
          onRetry={handleRetry}
          onDismiss={() => {/* Auto-dismissed on new message */}}
        />
      )}

      {/* Chat Input */}
      <ChatInput
        input={input}
        isLoading={isLoading}
        isSending={isSending}
        onInputChange={handleInputChangeWithDismiss}
        onSendMessage={handleSendMessage}
      />
    </div>
  );
}
