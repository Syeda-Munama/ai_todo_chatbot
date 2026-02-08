// ChatInput component
// Text input field with send button and validation
// Based on specs/006-chatkit-frontend/plan.md and FR-004, FR-017, FR-018, FR-022, FR-027

'use client';

import { useState, FormEvent, useRef, useEffect } from 'react';

interface ChatInputProps {
  input: string;
  isLoading: boolean;
  isSending: boolean;
  onInputChange: (value: string) => void;
  onSendMessage: () => void;
}

/**
 * ChatInput component
 *
 * Provides user input for chat messages with:
 * - Text input field with 5000 character limit (FR-009)
 * - Send button with loading state
 * - Input validation to prevent empty messages (FR-017, FR-022)
 * - Disabled state during loading/sending
 * - Auto-focus on mount
 * - Submit on Enter key
 */
export function ChatInput({
  input,
  isLoading,
  isSending,
  onInputChange,
  onSendMessage,
}: ChatInputProps) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [charCount, setCharCount] = useState(0);
  const isDisabled = isLoading || isSending;

  // Auto-focus on mount (FR-028)
  useEffect(() => {
    if (inputRef.current && !isDisabled) {
      inputRef.current.focus();
    }
  }, [isDisabled]);

  const handleSubmit = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();

    // Input validation: prevent empty message submission (FR-017, FR-022)
    const trimmedInput = input.trim();
    if (!trimmedInput || isDisabled) {
      return;
    }

    onSendMessage();
  };

  const handleInputChange = (value: string) => {
    // Enforce 5000 character limit (FR-009)
    if (value.length > 5000) {
      return;
    }
    onInputChange(value);
    setCharCount(value.length);
  };

  return (
    <form onSubmit={handleSubmit} className="border-t p-4 bg-white">
      <div className="flex gap-2">
        <div className="flex-1 relative">
          <input
            ref={inputRef}
            type="text"
            value={input}
            onChange={(e) => handleInputChange(e.target.value)}
            placeholder="Type your message..."
            disabled={isDisabled}
            className="w-full px-4 py-2 pr-16 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100 disabled:cursor-not-allowed"
            maxLength={5000}
            autoComplete="off"
            aria-label="Chat message input"
            aria-describedby="input-help"
            aria-disabled={isDisabled}
            aria-valuenow={charCount}
            aria-valuemax={5000}
          />
          {/* Character count indicator */}
          {input.length > 0 && (
            <span
              className={`absolute right-3 top-1/2 -translate-y-1/2 text-xs ${
                charCount > 4500 ? 'text-red-500' : 'text-gray-400'
              }`}
            >
              {charCount}/5000
            </span>
          )}
        </div>

        <button
          type="submit"
          disabled={isDisabled || !input.trim()}
          className={`px-6 py-2 text-white rounded-lg transition-colors ${
            isDisabled || !input.trim()
              ? 'bg-gray-400 cursor-not-allowed'
              : 'bg-blue-600 hover:bg-blue-700 active:bg-blue-800'
          }`}
          aria-label="Send message"
        >
          {isLoading || isSending ? 'Sending...' : 'Send'}
        </button>
      </div>

      {/* Input validation message */}
      {input.length === 0 && (
        <p id="input-help" className="text-xs text-gray-500 mt-2">
          Press Enter to send your message
        </p>
      )}
    </form>
  );
}
