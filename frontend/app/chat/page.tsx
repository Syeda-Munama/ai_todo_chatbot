// Chat page
// Main chat interface page
// Based on specs/006-chatkit-frontend/plan.md project structure and quickstart.md

'use client';

import { ChatContainer } from '@/components/chat/ChatContainer';
import ProtectedRoute from '@/src/components/auth/ProtectedRoute';

/**
 * Chat page
 *
 * Renders the main chat interface with:
 * - Protected route wrapper (requires authentication)
 * - Full-height layout
 * - ChatContainer component
 * - Basic layout with header and responsive design
 */
export default function ChatPage() {
  return (
    <ProtectedRoute>
      <div className="min-h-screen bg-gray-50">
        <div className="w-full max-w-7xl mx-auto px-0 sm:px-4">
          <ChatContainer />
        </div>
      </div>
    </ProtectedRoute>
  );
}
