// Next.js API route proxy for chat
// Handles JWT validation and proxies requests to FastAPI backend
// Based on specs/006-chatkit-frontend/plan.md Section 1.5 and contracts/api-contract.md

import { NextRequest, NextResponse } from 'next/server';

// Constants
const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';
const REQUEST_TIMEOUT = 30000; // 30 seconds

/**
 * POST /api/chat/proxy
 *
 * Proxies chat requests from Vercel AI SDK's useChat hook to FastAPI backend
 *
 * Flow:
 * 1. Extract JWT from Authorization header or cookie
 * 2. Validate JWT and extract user_id
 * 3. Parse request body (message, conversation_id)
 * 4. Call FastAPI backend at POST /api/{user_id}/chat
 * 5. Return response to useChat hook
 */
export async function POST(request: NextRequest) {
  try {
    // Step 1: Extract JWT token from request
    const token = extractJwtToken(request);

    if (!token) {
      return NextResponse.json(
        { detail: 'Authentication required' },
        { status: 401 }
      );
    }

    // Step 2: Decode JWT to extract user_id
    // Note: For production, use a proper JWT library like jose
    let userId: string;
    try {
      userId = extractUserIdFromJwt(token);
    } catch (error) {
      return NextResponse.json(
        { detail: 'Invalid or expired token' },
        { status: 401 }
      );
    }

    // Step 3: Parse request body
    const body = await request.json();
    const { messages, conversation_id } = body;

    // Extract the latest user message from messages array
    // Vercel AI SDK sends messages array, we need the last user message
    const lastUserMessage = messages
      .filter((m: any) => m.role === 'user')
      .pop();

    if (!lastUserMessage || !lastUserMessage.content) {
      return NextResponse.json(
        { detail: 'Message is required' },
        { status: 400 }
      );
    }

    // Step 4: Call FastAPI backend with timeout
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), REQUEST_TIMEOUT);

    try {
      const response = await fetch(
        `${BACKEND_URL}/api/${userId}/chat`,
        {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            message: lastUserMessage.content,
            conversation_id: conversation_id || null,
          }),
          signal: controller.signal,
        }
      );

      clearTimeout(timeoutId);

      // Step 5: Handle backend response
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({
          detail: 'Unknown error',
        }));

        // Map error status codes to user-friendly messages
        return handleErrorResponse(response.status, errorData);
      }

      const data = await response.json();

      // Step 6: Return response in stream-parts format expected by useChat
      // Format: "0:" + JSON.stringify(content) where 0 = text part type
      // The Vercel AI SDK requires this format even for non-streaming responses
      const encoder = new TextEncoder();
      const responseText = data.response || '';

      // Create a stream that sends the complete response as a text part
      const stream = new ReadableStream({
        start(controller) {
          // Send the text part with the content (format: "0":"content")
          const textPart = `0:${JSON.stringify(responseText)}\n`;
          controller.enqueue(encoder.encode(textPart));
          controller.close();
        }
      });

      return new Response(stream, {
        status: 200,
        headers: {
          'Content-Type': 'text/plain; charset=utf-8',
          'Cache-Control': 'no-cache, no-transform',
          'X-Conversation-ID': data.conversation_id || '',
        },
      });
    } catch (fetchError: any) {
      // Handle timeout or network errors
      if (fetchError.name === 'AbortError') {
        return NextResponse.json(
          { detail: 'Request timeout. Please try again.' },
          { status: 504 }
        );
      }

      throw fetchError;
    }
  } catch (error) {
    console.error('Chat proxy error:', error);
    return NextResponse.json(
      { detail: 'Internal server error' },
      { status: 500 }
    );
  }
}

/**
 * Extract JWT token from Authorization header or cookie
 */
function extractJwtToken(request: NextRequest): string | null {
  // Try Authorization header first
  const authHeader = request.headers.get('authorization');
  if (authHeader?.startsWith('Bearer ')) {
    return authHeader.substring(7);
  }

  // Try cookie as fallback (for Better Auth compatibility)
  const cookieHeader = request.headers.get('cookie');
  if (cookieHeader) {
    const cookies = cookieHeader.split(';').map((c) => c.trim());
    const sessionCookie = cookies.find((c) =>
      c.startsWith('auth-token=')
    );
    if (sessionCookie) {
      return sessionCookie.split('=')[1];
    }
  }

  return null;
}

/**
 * Extract user_id from JWT token
 * Note: This is a simplified implementation. In production, use a proper JWT library.
 * For Better Auth, you would typically use their getSession() method.
 *
 * For now, we'll decode the payload without verification since the backend
 * will verify the token. This is safe because we're just extracting the user_id
 * for routing purposes.
 */
function extractUserIdFromJwt(token: string): string {
  try {
    // JWT format: header.payload.signature
    const parts = token.split('.');
    if (parts.length !== 3) {
      throw new Error('Invalid JWT format');
    }

    // Decode payload (base64url)
    const payload = parts[1];
    const decoded = Buffer.from(payload, 'base64url').toString('utf-8');
    const jwtPayload = JSON.parse(decoded);

    // Extract user_id or sub (subject) claim
    const userId = jwtPayload.user_id || jwtPayload.sub || jwtPayload.userId;

    if (!userId) {
      throw new Error('user_id not found in token');
    }

    return String(userId);
  } catch (error) {
    console.error('Failed to decode JWT:', error);
    throw new Error('Invalid token format');
  }
}

/**
 * Handle error responses from backend with user-friendly messages
 */
function handleErrorResponse(status: number, errorData: { detail?: string }) {
  const errorMessages: Record<number, string> = {
    400: errorData.detail || 'Bad request',
    401: 'Session expired. Please log in again.',
    403: errorData.detail || 'Access denied',
    429: 'Too many requests. Please wait a moment and try again.',
    500: 'Service error. Please try again later.',
    503: 'Service temporarily unavailable. Please try again later.',
  };

  const message = errorMessages[status] || errorData.detail || 'An error occurred';

  return NextResponse.json({ detail: message }, { status });
}
