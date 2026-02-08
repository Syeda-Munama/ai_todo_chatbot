// ErrorMessage component
// Displays error messages with optional retry button
// Based on specs/006-chatkit-frontend/plan.md and FR-020, FR-023, FR-024

'use client';

interface ErrorMessageProps {
  error: Error;
  onRetry?: () => void;
  onDismiss?: () => void;
}

/**
 * ErrorMessage component
 *
 * Displays user-friendly error messages with:
 * - Clear error description (FR-020)
 * - Retry button for recoverable errors (FR-023)
 * - Auto-dismiss on new message (FR-023)
 * - Appropriate styling for severity
 */
export function ErrorMessage({ error, onRetry, onDismiss }: ErrorMessageProps) {
  const errorMessage = error.message || 'An unexpected error occurred';

  return (
    <div className="mx-4 mb-2 p-4 bg-red-50 border border-red-200 rounded-lg">
      <div className="flex items-start gap-3">
        <div className="text-red-500 text-xl">⚠️</div>

        <div className="flex-1">
          <h3 className="font-semibold text-red-800 mb-1">
            Something went wrong
          </h3>
          <p className="text-sm text-red-700">{errorMessage}</p>

          <div className="mt-3 flex gap-2">
            {onRetry && (
              <button
                onClick={onRetry}
                className="px-4 py-2 bg-red-600 text-white text-sm rounded-lg hover:bg-red-700 active:bg-red-800 transition-colors"
              >
                Try Again
              </button>
            )}

            {onDismiss && (
              <button
                onClick={onDismiss}
                className="px-4 py-2 text-red-700 text-sm hover:bg-red-100 rounded-lg transition-colors"
              >
                Dismiss
              </button>
            )}
          </div>
        </div>

        {/* Close button */}
        {onDismiss && (
          <button
            onClick={onDismiss}
            className="text-red-400 hover:text-red-600 transition-colors"
            aria-label="Dismiss error"
          >
            ✕
          </button>
        )}
      </div>
    </div>
  );
}
