import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Briefcase,
  CheckCircle2,
  Clock,
  FileText,
  GitBranch,
  UploadCloud,
  Users,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import api, { getErrorMessage } from '../services/api';
import type { AnalyticsOverview } from '../types';
import { ErrorBanner, LoadingState, PageHeader, StatCard } from '../components/UI';

export const DashboardPage: React.FC = () => {
  const [data, setData] = useState<AnalyticsOverview | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = async () => {
    setLoading(true);
    setError('');
    try {
      const res = await api.get('/analytics/overview');
      setData(res.data.data);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, []);

  if (loading) return <LoadingState label="Loading recruitment overview…" />;
  if (error) return <ErrorBanner message={error} onRetry={load} />;
  if (!data) return null;

  const { kpis } = data;

  return (
    <div>
      <PageHeader
        title="Recruitment Dashboard"
        subtitle="Live overview of job openings, resume screening progress, and pending human approvals."
        actions={
          <>
            <Link to="/jobs" className="hw-btn-secondary">Manage Jobs</Link>
            <Link to="/screening" className="hw-btn-primary">
              <UploadCloud className="h-4 w-4" /> Upload Resumes
            </Link>
          </>
        }
      />

      {kpis.workflows_awaiting_approval > 0 && (
        <div className="mb-6 flex flex-col gap-3 rounded-xl border border-amber-200 bg-amber-50 px-5 py-3.5 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-center gap-3 text-sm text-amber-900">
            <GitBranch className="h-4 w-4 shrink-0 text-amber-700" />
            <span>
              <strong>{kpis.workflows_awaiting_approval}</strong> multi-agent workflow(s) are paused at the human recruiter review gate awaiting approval.
            </span>
          </div>
          <Link to="/workflow" className="text-xs font-semibold text-amber-900 underline hover:text-amber-950 shrink-0">
            Review Workflows →
          </Link>
        </div>
      )}

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Job Openings" value={kpis.total_jobs} hint={`${kpis.open_jobs} active roles`} icon={<Briefcase className="h-5 w-5" />} />
        <StatCard label="Resumes Uploaded" value={kpis.total_resumes} hint={`${kpis.processed_candidates} screened`} icon={<FileText className="h-5 w-5" />} />
        <StatCard label="Awaiting Review" value={kpis.awaiting_review} hint="Human review queue" icon={<Clock className="h-5 w-5" />} />
        <StatCard label="Shortlisted" value={kpis.shortlisted} hint={`Avg match ${kpis.avg_match_score}/100`} icon={<CheckCircle2 className="h-5 w-5" />} />
      </div>

      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="hw-card p-6">
          <h2 className="text-base font-semibold text-navy-900">Candidates by Job Opening</h2>
          <p className="mt-0.5 text-xs text-slate-500">Total applicants vs recruiter-shortlisted counts</p>
          <div className="mt-4 h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.job_distribution} margin={{ top: 8, right: 12, left: -16, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="name" tick={{ fontSize: 11, fill: '#475569' }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: '#475569' }} />
                <Tooltip contentStyle={{ borderRadius: 8, borderColor: '#CBD5E1', fontSize: 12 }} />
                <Bar dataKey="candidates" name="Applicants" fill="#0F2744" radius={[4, 4, 0, 0]} />
                <Bar dataKey="shortlisted" name="Shortlisted" fill="#2B5B84" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="hw-card p-6">
          <h2 className="text-base font-semibold text-navy-900">Match Score Distribution</h2>
          <p className="mt-0.5 text-xs text-slate-500">Weighted candidate scores across all screened roles</p>
          <div className="mt-4 h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.score_distribution} margin={{ top: 8, right: 12, left: -16, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="range" tick={{ fontSize: 12, fill: '#475569' }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: '#475569' }} />
                <Tooltip contentStyle={{ borderRadius: 8, borderColor: '#CBD5E1', fontSize: 12 }} />
                <Bar dataKey="count" name="Candidates" fill="#1E4676" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="mt-6 hw-card overflow-hidden">
        <div className="flex items-center justify-between border-b border-slate-200 px-6 py-4">
          <h2 className="text-base font-semibold text-navy-900">Recent Recruitment Activity</h2>
          <Link to="/fairness" className="text-xs font-medium text-navy-700 hover:underline">Full Audit Log</Link>
        </div>
        <div className="divide-y divide-slate-100">
          {data.recent_activities.slice(0, 6).map((act) => (
            <div key={act.id} className="flex flex-col gap-1 px-6 py-3.5 sm:flex-row sm:items-center sm:justify-between">
              <div className="flex items-start gap-3">
                <div className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-md bg-navy-50 text-navy-800">
                  <Users className="h-3.5 w-3.5" />
                </div>
                <div>
                  <div className="text-sm font-medium text-slate-800">{act.details}</div>
                  <div className="text-xs text-slate-500">{act.actor} · {act.action.replace(/_/g, ' ')}</div>
                </div>
              </div>
              <div className="text-xs text-slate-400 shrink-0">
                {new Date(act.timestamp).toLocaleString()}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
