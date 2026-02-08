// ToolCallCard component
// Displays tool call information with expand/collapse functionality
// Based on specs/006-chatkit-frontend/plan.md and FR-014

'use client';

import { useState } from 'react';
import { ToolCallInfo } from '@/lib/chat';

interface ToolCallCardProps {
  toolCall: ToolCallInfo;
}

/**
 * ToolCallCard component
 *
 * Displays tool call transparency with:
 * - Tool name and icon
 * - Expand/collapse functionality (FR-014)
 * - Tool parameters display
 * - Tool result display
 * - Success/failure status indication
 */
export function ToolCallCard({ toolCall }: ToolCallCardProps) {
  const [isExpanded, setIsExpanded] = useState(false);

  // Determine if tool call was successful
  const isSuccess = toolCall.result && typeof toolCall.result === 'object' && 'success' in toolCall.result;
  const statusIcon = isSuccess ? '✅' : '⚠️';

  return (
    <div className="bg-gray-100 rounded-lg p-3 text-sm border border-gray-200">
      <button
        onClick={() => setIsExpanded(!isExpanded)}
        className="flex items-center gap-2 font-semibold text-gray-700 hover:text-gray-900 w-full text-left"
        aria-expanded={isExpanded}
        aria-label={`Toggle ${toolCall.tool_name} details`}
      >
        <span>{statusIcon}</span>
        <span>🔧</span>
        <span className="flex-1">Tool: {toolCall.tool_name}</span>
        <span className="text-gray-400 text-xs">
          {isExpanded ? '▼' : '▶'}
        </span>
      </button>

      {isExpanded && (
        <div className="mt-3 space-y-3 text-xs text-gray-600">
          {/* Parameters section */}
          <div>
            <strong className="block mb-1 text-gray-700">Parameters:</strong>
            <pre className="p-2 bg-white rounded border border-gray-200 overflow-x-auto text-xs">
              {JSON.stringify(toolCall.parameters, null, 2)}
            </pre>
          </div>

          {/* Result section */}
          <div>
            <strong className="block mb-1 text-gray-700">Result:</strong>
            <pre className="p-2 bg-white rounded border border-gray-200 overflow-x-auto text-xs max-h-48 overflow-y-auto">
              {JSON.stringify(toolCall.result, null, 2)}
            </pre>
          </div>

          {/* Tool call ID reference */}
          <div className="text-xs text-gray-400">
            ID: {toolCall.tool_call_id}
          </div>
        </div>
      )}
    </div>
  );
}
