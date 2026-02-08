'use client';

import React from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/src/context/auth-context';
import LoginForm from '@/src/components/auth/LoginForm';

const SignInPage = () => {
  const router = useRouter();
  const { user } = useAuth();

  // Redirect to dashboard if already authenticated
  React.useEffect(() => {
    if (user) {
      router.push('/dashboard');
    }
  }, [user, router]);

  if (user) {
    return null; // Render nothing while redirecting
  }

  return (
    <div className="min-h-screen flex items-center justify-center py-12 px-4 sm:px-6 lg:px-8">
      <LoginForm
        onSuccess={() => router.push('/dashboard')}
      />
    </div>
  );
};

export default SignInPage;
