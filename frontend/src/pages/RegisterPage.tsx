import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { getErrorMessage } from '../services/api';
import { BrandLogo, ErrorBanner } from '../components/UI';

export const RegisterPage: React.FC = () => {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [name, setName] = useState('');
  const [company, setCompany] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    if (name.trim().length < 2) return setError('Full name must be at least 2 characters.');
    if (!email.includes('@')) return setError('Enter a valid email address.');
    if (password.length < 6) return setError('Password must be at least 6 characters.');

    setSubmitting(true);
    try {
      await register(name.trim(), email.trim(), password, company.trim() || 'Hiring Team');
      navigate('/dashboard');
    } catch (err) {
      setError(getErrorMessage(err, 'Registration failed.'));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-slatebg flex flex-col justify-center px-4 py-12">
      <div className="mx-auto w-full max-w-md">
        <div className="mb-8 flex justify-center">
          <Link to="/"><BrandLogo /></Link>
        </div>
        <div className="hw-card p-8">
          <h1 className="text-xl font-semibold text-navy-900">Create recruiter account</h1>
          <p className="mt-1 text-sm text-slate-500">Set up your HireWise AI screening workspace.</p>

          {error && <div className="mt-4"><ErrorBanner message={error} /></div>}

          <form onSubmit={handleSubmit} className="mt-6 space-y-4">
            <div>
              <label htmlFor="reg-name" className="hw-label">Full Name</label>
              <input id="reg-name" className="hw-input" placeholder="e.g. Priya Deshmukh" value={name} onChange={(e) => setName(e.target.value)} required />
            </div>
            <div>
              <label htmlFor="reg-company" className="hw-label">Organization</label>
              <input id="reg-company" className="hw-input" placeholder="e.g. Acme Engineering" value={company} onChange={(e) => setCompany(e.target.value)} />
            </div>
            <div>
              <label htmlFor="reg-email" className="hw-label">Work Email</label>
              <input id="reg-email" type="email" className="hw-input" placeholder="you@company.com" value={email} onChange={(e) => setEmail(e.target.value)} required />
            </div>
            <div>
              <label htmlFor="reg-password" className="hw-label">Password</label>
              <input id="reg-password" type="password" className="hw-input" placeholder="Minimum 6 characters" value={password} onChange={(e) => setPassword(e.target.value)} required />
            </div>
            <button id="reg-submit" type="submit" disabled={submitting} className="hw-btn-primary w-full">
              {submitting ? 'Creating account…' : 'Create Account'} <ArrowRight className="h-4 w-4" />
            </button>
          </form>

          <p className="mt-6 text-center text-sm text-slate-600">
            Already registered?{' '}
            <Link to="/login" className="font-medium text-navy-800 underline hover:text-navy-900">
              Sign in
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
};
