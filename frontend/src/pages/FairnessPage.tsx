import React, { useEffect, useState } from 'react';
import { Scale, ShieldCheck } from 'lucide-react';
import api, { getErrorMessage } from '../services/api';
import type { AuditLog, FairnessAuditItem } from '../types';
import { ErrorBanner, LoadingState, PageHeader, StatCard } from '../components/UI';

interface FairnessData {
  excluded_attributes: string[];
  total_audited: number;
  flagged_for_review: number;
  human_overrides_count: number;
  audits: FairnessAuditItem[];
  recent_audit_logs: AuditLog[];
  disclaimer: string;
}

export const FairnessPage: React.FC = () => {
  const [data, setData] = useState<FairnessData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    api.get('/screening/fairness')
      .then((res) => setData(res.data.data))
      .catch((err) => setError(getErrorMessage(err)))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingState label="Running fairness audit checks…" />;
  if (error) return <ErrorBanner message={error} />;
  if (!data) return null;

  return (
    <div>
      <PageHeader
        title="Responsible AI & Fairness Audit"
        subtitle="Sensitive attribute exclusion, unsupported-claim checks, and immutable recruiter audit trail."
      />

      <div className="mb-6 rounded-xl border border-navy-200 bg-navy-50 px-5 py-4 text-sm text-navy-900">
        <strong>Transparency Notice:</strong> {data.disclaimer}
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3 mb-6">
        <StatCard label="Candidates Audited" value={data.total_audited} icon={<Scale className="h-5 w-5" />} />
        <StatCard label="Flagged for Review" value={data.flagged_for_review} hint="Unsupported claims or sensitive mentions" icon={<ShieldCheck className="h-5 w-5" />} />
        <StatCard label="Human Overrides" value={data.human_overrides_count} hint="Recorded recruiter adjustments" icon={<Scale className="h-5 w-5" />} />
      </div>

      <div className="hw-card p-6 mb-6">
        <h2 className="text-base font-semibold text-navy-900">Attributes Strictly Excluded From Scoring</h2>
        <div className="mt-3 flex flex-wrap gap-2">
          {data.excluded_attributes.map((attr) => (
            <span key={attr} className="rounded-md bg-slate-100 border border-slate-200 px-3 py-1 text-xs font-medium text-slate-700 capitalize">
              {attr.replace(/_/g, ' ')}
            </span>
          ))}
        </div>
      </div>

      <div className="hw-card overflow-x-auto mb-6">
        <div className="border-b border-slate-200 px-6 py-4">
          <h2 className="text-base font-semibold text-navy-900">Per-Candidate Consistency Checks</h2>
        </div>
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-50 text-xs font-semibold uppercase tracking-wide text-slate-500 border-b border-slate-200">
            <tr>
              <th className="px-5 py-3">Candidate</th>
              <th className="px-5 py-3">Consistency</th>
              <th className="px-5 py-3">Excluded Sensitive Mentions</th>
              <th className="px-5 py-3">Unsupported Claims</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {data.audits.map((a) => (
              <tr key={a.candidate_id}>
                <td className="px-5 py-3.5 font-medium text-navy-900">{a.candidate_name}</td>
                <td className="px-5 py-3.5">
                  <span className={`hw-badge ${a.consistency_status === 'Consistent' ? 'bg-emerald-50 text-emerald-700 border border-emerald-200' : 'bg-amber-50 text-amber-700 border border-amber-200'}`}>
                    {a.consistency_status}
                  </span>
                </td>
                <td className="px-5 py-3.5 text-xs text-slate-600">{a.detected_sensitive_mentions_in_resume.join(', ') || 'None detected'}</td>
                <td className="px-5 py-3.5 text-xs text-slate-600">{a.unsupported_claims_detected.join('; ') || 'None detected'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="hw-card overflow-x-auto">
        <div className="border-b border-slate-200 px-6 py-4">
          <h2 className="text-base font-semibold text-navy-900">System & Recruiter Audit History</h2>
        </div>
        <div className="divide-y divide-slate-100 max-h-80 overflow-y-auto">
          {data.recent_audit_logs.map((log) => (
            <div key={log.id} className="flex flex-col gap-1 px-6 py-3 sm:flex-row sm:items-center sm:justify-between text-xs">
              <div>
                <span className="font-semibold text-navy-900">{log.action.replace(/_/g, ' ')}</span>
                <span className="text-slate-500"> · {log.actor} — </span>
                <span className="text-slate-700">{log.details}</span>
              </div>
              <span className="text-slate-400 shrink-0">{new Date(log.timestamp).toLocaleString()}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
