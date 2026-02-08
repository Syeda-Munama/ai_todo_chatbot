'use client';

import { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { useRouter } from 'next/navigation';
import { authApi } from '@/src/lib/api';
import { User } from '@/src/lib/types';

interface AuthContextType {
  user: User | null;
  loading: boolean;
  signUp: (email: string, password: string, name?: string) => Promise<void>;
  signIn: (email: string, password: string) => Promise<void>;
  signOut: () => void;
  isAuthenticated: () => boolean;
  error: string | null;
  clearError: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const useAuth = (): AuthContextType => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

interface AuthProviderProps {
  children: ReactNode;
}

export const AuthProvider = ({ children }: AuthProviderProps) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const router = useRouter();

  // Check if user is authenticated on initial load
  useEffect(() => {
    const initAuth = async () => {
      try {
        // Only check if token exists
        const token = localStorage.getItem('auth-token');
        if (!token) {
          setLoading(false);
          return;
        }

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
        throw new Error(response.error);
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
        throw new Error(response.error);
      }
    } catch (err: any) {
      setError(err.message || 'Sign in failed');
      throw err;
    }
  };

  const signOut = () => {
    authApi.signOut();
    setUser(null);
    setError(null);
    router.push('/sign-in');
  };

  const isAuthenticated = () => {
    return !!user;
  };

  const clearError = () => {
    setError(null);
  };

  const value = {
    user,
    loading,
    signUp,
    signIn,
    signOut,
    isAuthenticated,
    error,
    clearError
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};