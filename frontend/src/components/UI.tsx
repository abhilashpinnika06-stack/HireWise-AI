import React from 'react';
import { AlertCircle, Loader2 } from 'lucide-react';

export const PageHeader: React.FC<{
  title: string;
  subtitle?: string;
  actions?: React.ReactNode;
}> = ({ title, subtitle, actions }) => (
  <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
    <div>
      <h1 className="text-2xl font-semibold tracking-tight text-navy-900">{title}</h1>
      {subtitle && <p className="mt-1 text-sm text-slate-500">{subtitle}</p>}
    </div>
    {actions && <div className="flex flex-wrap items-center gap-2.5">{actions}</div>}
  </div>
);

export const LoadingState: React.FC<{ label?: string }> = ({ label = 'Loading data…' }) => (
  <div className="flex flex-col items-center justify-center py-20 text-slate-500">
    <Loader2 className="h-7 w-7 animate-spin text-navy-700" />
    <p className="mt-3 text-sm">{label}</p>
  </div>
);

export const ErrorBanner: React.FC<{ message: string; onRetry?: () => void }> = ({ message, onRetry }) => (
  <div className="flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800">
    <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-red-600" />
    <div className="flex-1">{message}</div>
    {onRetry && (
      <button onClick={onRetry} className="font-medium underline hover:text-red-950">
        Retry
      </button>
    )}
  </div>
);

export const StatusBadge: React.FC<{ status: string }> = ({ status }) => {
  const styles: Record<string, string> = {
    shortlisted: 'bg-emerald-50 text-emerald-700 border border-emerald-200',
    interview_scheduled: 'bg-sky-50 text-sky-700 border border-sky-200',
    awaiting_review: 'bg-amber-50 text-amber-700 border border-amber-200',
    awaiting_human_approval: 'bg-amber-50 text-amber-700 border border-amber-200',
    on_hold: 'bg-slate-100 text-slate-700 border border-slate-200',
    withdrawn: 'bg-slate-100 text-slate-500 border border-slate-200',
    completed: 'bg-emerald-50 text-emerald-700 border border-emerald-200',
    paused: 'bg-amber-50 text-amber-700 border border-amber-200',
    open: 'bg-emerald-50 text-emerald-700 border border-emerald-200',
    closed: 'bg-slate-100 text-slate-600 border border-slate-200',
    failed: 'bg-red-50 text-red-700 border border-red-200',
  };
  const cls = styles[status] || 'bg-slate-100 text-slate-700 border border-slate-200';
  return (
    <span className={`hw-badge capitalize ${cls}`}>
      {status.replace(/_/g, ' ')}
    </span>
  );
};

export const ScorePill: React.FC<{ score: number }> = ({ score }) => {
  const cls =
    score >= 82
      ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
      : score >= 65
        ? 'bg-sky-50 text-sky-700 border-sky-200'
        : 'bg-amber-50 text-amber-700 border-amber-200';
  return (
    <span className={`inline-flex items-center rounded-md border px-2.5 py-0.5 text-xs font-semibold tabular-nums ${cls}`}>
      {Number(score || 0).toFixed(1)}/100
    </span>
  );
};

export const StatCard: React.FC<{
  label: string;
  value: string | number;
  hint?: string;
  icon: React.ReactNode;
}> = ({ label, value, hint, icon }) => (
  <div className="hw-card p-5 transition-shadow hover:shadow-elevated">
    <div className="flex items-start justify-between">
      <div>
        <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">{label}</p>
        <p className="mt-2 text-3xl font-semibold tracking-tight text-navy-900 tabular-nums">{value}</p>
        {hint && <p className="mt-1 text-xs text-slate-500">{hint}</p>}
      </div>
      <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-navy-50 text-navy-800">
        {icon}
      </div>
    </div>
  </div>
);

export const BrandLogo: React.FC<{ dark?: boolean }> = ({ dark = false }) => (
  <div className="flex items-center gap-2.5">
    <div className={`flex h-9 w-9 items-center justify-center rounded-lg font-bold text-sm tracking-tight ${dark ? 'bg-white text-navy-900' : 'bg-navy-900 text-white'}`}>
      HW
    </div>
    <div>
      <div className={`text-sm font-bold leading-none tracking-tight ${dark ? 'text-white' : 'text-navy-900'}`}>
        HireWise AI
      </div>
      <div className={`mt-0.5 text-[10px] font-medium tracking-wide ${dark ? 'text-slate-300' : 'text-slate-500'}`}>
        Smarter Recruitment
      </div>
    </div>
  </div>
);
