import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { authApi } from '@/src/lib/api';
import { User } from '@/src/lib/types';

interface UseAuthReturn {
  user: User | null;
  loading: boolean;
  signUp: (email: string, password: string, name?: string) => Promise<void>;
  signIn: (email: string, password: string) => Promise<void>;
  signOut: () => void;
  isAuthenticated: () => boolean;
  error: string | null;
  clearError: () => void;
}

export const useAuth = (): UseAuthReturn => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const router = useRouter();

  // Check if user is authenticated on initial load
  useEffect(() => {
    const initAuth = async () => {
      try {
        const response = await authApi.getCurrentUser();
        if (response.data) {
          setUser(response.data.user);
        }
      } catch (err) {
        // Token might be invalid/expired, clear it
        localStorage.removeItem('auth-token');
      } finally {
        setLoading(false);
      }
    };

    initAuth();
  }, []);

  const signUp = async (email: string, password: string, name?: string) => {
    try {
      setError(null);
      const response = await authApi.signUp(email, password, name);

      if (response.data) {
        setUser(response.data.user);
        // Store token in localStorage
        localStorage.setItem('auth-token', response.data.access_token);
        router.push('/dashboard');
      } else if (response.error) {
        setError(response.error);
      }
    } catch (err: any) {
      setError(err.message || 'Sign up failed');
      throw err;
    }
  };

  const signIn = async (email: string, password: string) => {
    try {
      setError(null);
      const response = await authApi.signIn(email, password);

      if (response.data) {
        setUser(response.data.user);
        // Store token in localStorage
        localStorage.setItem('auth-token', response.data.access_token);
        router.push('/dashboard');
      } else if (response.error) {
        setError(response.error);
      }
    } catch (err: any) {
      setError(err.message || 'Sign in failed');
      throw err;
    }
  };

  const signOut = () => {
    authApi.signOut();
    setUser(null);
    router.push('/sign-in');
  };

  const isAuthenticated = () => {
    return !!user;
  };

  const clearError = () => {
    setError(null);
  };

  return {
    user,
    loading,
    signUp,
    signIn,
    signOut,
    isAuthenticated,
    error,
    clearError
  };
};