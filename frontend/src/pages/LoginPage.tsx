import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight, KeyRound } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { getErrorMessage } from '../services/api';
import { BrandLogo, ErrorBanner } from '../components/UI';

export const LoginPage: React.FC = () => {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    if (!email.includes('@') || !password) {
      setError('Please enter a valid email and password.');
      return;
    }
    setSubmitting(true);
    try {
      await login(email.trim(), password);
      navigate('/dashboard');
    } catch (err) {
      setError(getErrorMessage(err, 'Invalid credentials.'));
    } finally {
      setSubmitting(false);
    }
  };

  const fillDemo = () => {
    setEmail('recruiter@hirewise.ai');
    setPassword('Demo@12345');
  };

  return (
    <div className="min-h-screen bg-slatebg flex flex-col justify-center px-4 py-12">
      <div className="mx-auto w-full max-w-md">
        <div className="mb-8 flex justify-center">
          <Link to="/"><BrandLogo /></Link>
        </div>
        <div className="hw-card p-8">
          <h1 className="text-xl font-semibold text-navy-900">Sign in to HireWise AI</h1>
          <p className="mt-1 text-sm text-slate-500">Access your recruitment dashboard and screening workspace.</p>

          {error && <div className="mt-4"><ErrorBanner message={error} /></div>}

          <form onSubmit={handleSubmit} className="mt-6 space-y-4">
            <div>
              <label htmlFor="login-email" className="hw-label">Work Email</label>
              <input
                id="login-email"
                type="email"
                className="hw-input"
                placeholder="you@company.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>
            <div>
              <label htmlFor="login-password" className="hw-label">Password</label>
              <input
                id="login-password"
                type="password"
                className="hw-input"
                placeholder="Enter your password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
            </div>
            <button id="login-submit" type="submit" disabled={submitting} className="hw-btn-primary w-full">
              {submitting ? 'Signing in…' : 'Sign In'} <ArrowRight className="h-4 w-4" />
            </button>
          </form>

          <div className="mt-6 rounded-lg border border-slate-200 bg-navy-50/70 p-3.5">
            <div className="flex items-center justify-between gap-2">
              <div className="text-xs text-slate-600">
                <span className="font-semibold text-navy-900">Demo Recruiter:</span> recruiter@hirewise.ai / Demo@12345
              </div>
              <button
                type="button"
                id="fill-demo-credentials"
                onClick={fillDemo}
                className="inline-flex shrink-0 items-center gap-1 rounded-md border border-navy-200 bg-white px-2.5 py-1 text-xs font-medium text-navy-800 hover:bg-navy-100"
              >
                <KeyRound className="h-3 w-3" /> Fill
              </button>
            </div>
          </div>

          <p className="mt-6 text-center text-sm text-slate-600">
            New recruiter?{' '}
            <Link to="/register" className="font-medium text-navy-800 underline hover:text-navy-900">
              Create an account
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
};
