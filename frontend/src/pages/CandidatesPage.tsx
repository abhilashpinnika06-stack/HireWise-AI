import React, { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { Search } from 'lucide-react';
import api, { getErrorMessage } from '../services/api';
import type { Candidate, Job } from '../types';
import { ErrorBanner, LoadingState, PageHeader, ScorePill, StatusBadge } from '../components/UI';

export const CandidatesPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const [candidates, setCandidates] = useState<Candidate[]>([]);
  const [jobs, setJobs] = useState<Job[]>([]);
  const [jobFilter, setJobFilter] = useState(searchParams.get('job_id') || '');
  const [statusFilter, setStatusFilter] = useState('');
  const [search, setSearch] = useState('');
  const [sortBy, setSortBy] = useState('score');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = async () => {
    setLoading(true);
    try {
      const [cRes, jRes] = await Promise.all([
        api.get('/candidates', { params: { job_id: jobFilter || undefined, status: statusFilter || undefined, search: search || undefined, sort_by: sortBy } }),
        api.get('/jobs'),
      ]);
      setCandidates(cRes.data.data);
      setJobs(jRes.data.data);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, [jobFilter, statusFilter, sortBy]);

  const updateStatus = async (id: string, status: string) => {
    try {
      await api.patch(`/candidates/${id}/status`, { status });
      await load();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  };

  return (
    <div>
      <PageHeader
        title="Candidate Management & Ranking"
        subtitle="Ranked for human recruiter review. HireWise AI never automatically rejects candidates."
        actions={<Link to="/compare" className="hw-btn-secondary">Compare Profiles</Link>}
      />

      {error && <div className="mb-4"><ErrorBanner message={error} onRetry={load} /></div>}

      <div className="mb-5 hw-card p-4 grid grid-cols-1 gap-3 md:grid-cols-4">
        <div className="relative">
          <Search className="h-4 w-4 text-slate-400 absolute left-3 top-3" />
          <input
            className="hw-input pl-9"
            placeholder="Search name, email, or skill…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && load()}
          />
        </div>
        <select className="hw-input" value={jobFilter} onChange={(e) => setJobFilter(e.target.value)}>
          <option value="">All Job Openings</option>
          {jobs.map((j) => <option key={j.id} value={j.id}>{j.title}</option>)}
        </select>
        <select className="hw-input" value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
          <option value="">All Statuses</option>
          <option value="awaiting_review">Awaiting Review</option>
          <option value="shortlisted">Shortlisted</option>
          <option value="interview_scheduled">Interview Scheduled</option>
          <option value="on_hold">On Hold</option>
        </select>
        <select className="hw-input" value={sortBy} onChange={(e) => setSortBy(e.target.value)}>
          <option value="score">Sort by Match Score</option>
          <option value="name">Sort by Name</option>
          <option value="date">Sort by Latest Upload</option>
        </select>
      </div>

      {loading ? (
        <LoadingState label="Ranking candidates…" />
      ) : (
        <div className="hw-card overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-200 bg-slate-50 text-xs font-semibold uppercase tracking-wide text-slate-500">
              <tr>
                <th className="px-5 py-3.5">Candidate</th>
                <th className="px-5 py-3.5">Target Role</th>
                <th className="px-5 py-3.5">Match Score</th>
                <th className="px-5 py-3.5">Key Skills</th>
                <th className="px-5 py-3.5">Status</th>
                <th className="px-5 py-3.5 text-right">Recruiter Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {candidates.map((c) => (
                <tr key={c.id} className="hover:bg-slate-50/70 transition">
                  <td className="px-5 py-4">
                    <Link to={`/candidates/${c.id}`} className="font-semibold text-navy-900 hover:underline">
                      {c.name}
                    </Link>
                    <div className="text-xs text-slate-500">{c.email || 'Email not specified'}</div>
                  </td>
                  <td className="px-5 py-4 text-slate-700">{c.job_title}</td>
                  <td className="px-5 py-4"><ScorePill score={c.score ?? 0} /></td>
                  <td className="px-5 py-4">
                    <div className="flex flex-wrap gap-1 max-w-[240px]">
                      {(c.parsed_resume?.technical_skills || []).slice(0, 3).map((sk) => (
                        <span key={sk} className="rounded bg-slate-100 px-1.5 py-0.5 text-[11px] text-slate-700">{sk}</span>
                      ))}
                    </div>
                  </td>
                  <td className="px-5 py-4"><StatusBadge status={c.status} /></td>
                  <td className="px-5 py-4 text-right">
                    <div className="inline-flex items-center gap-2">
                      <select
                        className="rounded-md border border-slate-300 bg-white px-2 py-1 text-xs text-slate-700"
                        value={c.status}
                        onChange={(e) => updateStatus(c.id, e.target.value)}
                      >
                        <option value="awaiting_review">Awaiting Review</option>
                        <option value="shortlisted">Shortlist</option>
                        <option value="interview_scheduled">Interview</option>
                        <option value="on_hold">On Hold</option>
                      </select>
                      <Link to={`/candidates/${c.id}`} className="text-xs font-medium text-navy-800 hover:underline">
                        View
                      </Link>
                    </div>
                  </td>
                </tr>
              ))}
              {candidates.length === 0 && (
                <tr>
                  <td colSpan={6} className="px-5 py-12 text-center text-sm text-slate-500">
                    No candidates match your current filter.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};
