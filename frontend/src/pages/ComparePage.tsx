import React, { useEffect, useState } from 'react';
import { Download } from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import api, { downloadReport, getErrorMessage } from '../services/api';
import type { Candidate } from '../types';
import { ErrorBanner, LoadingState, PageHeader, ScorePill, StatusBadge } from '../components/UI';

const COLORS = ['#0F2744', '#2B5B84', '#5A8AB5', '#94A3B8'];

export const ComparePage: React.FC = () => {
  const [candidates, setCandidates] = useState<Candidate[]>([]);
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [compared, setCompared] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    api.get('/candidates').then((res) => {
      const list: Candidate[] = res.data.data || [];
      setCandidates(list);
      const defaults = list.slice(0, 2).map((c) => c.id);
      setSelectedIds(defaults);
      if (defaults.length >= 2) {
        api.post('/screening/compare', { candidate_ids: defaults }).then((r) => setCompared(r.data.data || []));
      }
    }).catch((err) => setError(getErrorMessage(err))).finally(() => setLoading(false));
  }, []);

  const toggle = (id: string) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : prev.length < 4 ? [...prev, id] : prev
    );
  };

  const runCompare = async () => {
    if (selectedIds.length < 2) return setError('Select at least 2 candidates to compare.');
    setError('');
    try {
      const res = await api.post('/screening/compare', { candidate_ids: selectedIds });
      setCompared(res.data.data || []);
    } catch (err) {
      setError(getErrorMessage(err));
    }
  };

  if (loading) return <LoadingState label="Loading candidates for comparison…" />;

  const chartData = [
    { metric: 'Req Skills (40)' },
    { metric: 'Experience (25)' },
    { metric: 'Education (15)' },
    { metric: 'Pref Skills (10)' },
    { metric: 'Projects (10)' },
  ].map((row, idx) => {
    const out: Record<string, string | number> = { metric: row.metric };
    compared.forEach((item) => {
      const bd = item.screening?.score_breakdown || {};
      const keys = ['required_skills', 'experience', 'education', 'preferred_skills', 'projects_certifications'];
      out[item.candidate.name] = bd[keys[idx]] ?? 0;
    });
    return out;
  });

  return (
    <div>
      <PageHeader
        title="Candidate Comparison"
        subtitle="Compare up to 4 candidates side by side with weighted evidence breakdowns."
        actions={
          <button onClick={() => downloadReport({ type: 'candidate_comparison', format: 'pdf' })} className="hw-btn-secondary">
            <Download className="h-4 w-4" /> Export Comparison PDF
          </button>
        }
      />

      {error && <div className="mb-4"><ErrorBanner message={error} /></div>}

      <div className="hw-card p-5 mb-6">
        <div className="flex flex-wrap items-center justify-between gap-3 mb-3">
          <div className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            Select 2–4 Candidates ({selectedIds.length} selected)
          </div>
          <button onClick={runCompare} className="hw-btn-primary py-1.5 text-xs">Compare Selected</button>
        </div>
        <div className="flex flex-wrap gap-2">
          {candidates.map((c) => {
            const active = selectedIds.includes(c.id);
            return (
              <button
                key={c.id}
                onClick={() => toggle(c.id)}
                className={`rounded-lg border px-3 py-1.5 text-xs font-medium transition ${
                  active ? 'border-navy-900 bg-navy-900 text-white' : 'border-slate-300 bg-white text-slate-700 hover:bg-slate-50'
                }`}
              >
                {c.name} ({(c.score ?? 0).toFixed(0)})
              </button>
            );
          })}
        </div>
      </div>

      {compared.length >= 2 && (
        <>
          <div className="hw-card p-6 mb-6">
            <h2 className="text-base font-semibold text-navy-900">Weighted Category Comparison</h2>
            <div className="mt-4 h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                  <XAxis dataKey="metric" tick={{ fontSize: 12, fill: '#475569' }} />
                  <YAxis tick={{ fontSize: 12, fill: '#475569' }} />
                  <Tooltip contentStyle={{ borderRadius: 8, fontSize: 12 }} />
                  <Legend wrapperStyle={{ fontSize: 12 }} />
                  {compared.map((item, i) => (
                    <Bar key={item.candidate.id} dataKey={item.candidate.name} fill={COLORS[i % COLORS.length]} radius={[4, 4, 0, 0]} />
                  ))}
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="hw-card overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-slate-200 bg-slate-50 text-xs font-semibold uppercase tracking-wide text-slate-500">
                <tr>
                  <th className="px-5 py-3.5">Criterion</th>
                  {compared.map((item) => (
                    <th key={item.candidate.id} className="px-5 py-3.5 text-navy-900">{item.candidate.name}</th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                <tr>
                  <td className="px-5 py-3 font-medium text-slate-600">Target Role</td>
                  {compared.map((item) => <td key={item.candidate.id} className="px-5 py-3">{item.job?.title || 'Unassigned'}</td>)}
                </tr>
                <tr>
                  <td className="px-5 py-3 font-medium text-slate-600">Match Score</td>
                  {compared.map((item) => <td key={item.candidate.id} className="px-5 py-3"><ScorePill score={item.screening?.overall_score ?? 0} /></td>)}
                </tr>
                <tr>
                  <td className="px-5 py-3 font-medium text-slate-600">Status</td>
                  {compared.map((item) => <td key={item.candidate.id} className="px-5 py-3"><StatusBadge status={item.candidate.status} /></td>)}
                </tr>
                <tr>
                  <td className="px-5 py-3 font-medium text-slate-600">Experience</td>
                  {compared.map((item) => <td key={item.candidate.id} className="px-5 py-3 text-xs">{item.screening?.experience_comparison || 'Not evaluated'}</td>)}
                </tr>
                <tr>
                  <td className="px-5 py-3 font-medium text-slate-600">Matching Skills</td>
                  {compared.map((item) => <td key={item.candidate.id} className="px-5 py-3 text-xs">{(item.screening?.matching_skills || []).join(', ') || 'None'}</td>)}
                </tr>
                <tr>
                  <td className="px-5 py-3 font-medium text-slate-600">Skill Gaps</td>
                  {compared.map((item) => <td key={item.candidate.id} className="px-5 py-3 text-xs text-amber-800">{(item.screening?.missing_skills || []).join(', ') || 'None identified'}</td>)}
                </tr>
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
};
