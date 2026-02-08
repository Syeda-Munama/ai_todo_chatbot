// useChatPersistence hook
// Manages conversation_id in localStorage
// Based on specs/006-chatkit-frontend/data-model.md and plan.md

'use client';

import { useState, useEffect } from 'react';

const CONVERSATION_ID_KEY = 'chat_conversation_id';

/**
 * Custom hook to manage conversation_id persistence in localStorage
 * Enables multi-turn conversations to maintain context across page refreshes
 *
 * @returns Object with conversationId, saveConversationId, and clearConversationId
 */
export function useChatPersistence() {
  // Initialize state from localStorage on client-side only
  const [conversationId, setConversationId] = useState<string | null>(() => {
    if (typeof window !== 'undefined') {
      return localStorage.getItem(CONVERSATION_ID_KEY);
    }
    return null;
  });

  /**
   * Save conversation_id to localStorage and state
   */
  const saveConversationId = (id: string) => {
    setConversationId(id);
    if (typeof window !== 'undefined') {
      localStorage.setItem(CONVERSATION_ID_KEY, id);
    }
  };

  /**
   * Clear conversation_id from localStorage and state
   * Useful for starting a new conversation or logout
   */
  const clearConversationId = () => {
    setConversationId(null);
    if (typeof window !== 'undefined') {
      localStorage.removeItem(CONVERSATION_ID_KEY);
    }
  };

  // Sync with localStorage changes (e.g., from other tabs)
  useEffect(() => {
    const handleStorageChange = (e: StorageEvent) => {
      if (e.key === CONVERSATION_ID_KEY && e.newValue !== conversationId) {
        setConversationId(e.newValue);
      }
    };

    if (typeof window !== 'undefined') {
      window.addEventListener('storage', handleStorageChange);
      return () => window.removeEventListener('storage', handleStorageChange);
    }
  }, [conversationId]);

  return {
    conversationId,
    saveConversationId,
    clearConversationId,
  };
}
