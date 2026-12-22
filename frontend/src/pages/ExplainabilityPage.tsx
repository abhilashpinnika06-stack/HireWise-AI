import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Lightbulb } from 'lucide-react';
import api, { getErrorMessage } from '../services/api';
import type { ScreeningResult } from '../types';
import { ErrorBanner, LoadingState, PageHeader, ScorePill } from '../components/UI';

export const ExplainabilityPage: React.FC = () => {
  const [results, setResults] = useState<ScreeningResult[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    api.get('/screening/results')
      .then((res) => setResults(res.data.data || []))
      .catch((err) => setError(getErrorMessage(err)))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingState label="Loading explainability insights…" />;
  if (error) return <ErrorBanner message={error} />;

  return (
    <div>
      <PageHeader
        title="Explainable AI Insights"
        subtitle="Transparent rationale behind every score—matching evidence, missing requirements, and uncertain fields flagged for human verification."
      />

      <div className="space-y-5">
        {results.map((r) => (
          <div key={r.id} className="hw-card p-6">
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-4">
              <div className="flex items-center gap-3">
                <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-navy-50 text-navy-800">
                  <Lightbulb className="h-4 w-4" />
                </div>
                <div>
                  <Link to={`/candidates/${r.candidate_id}`} className="text-base font-semibold text-navy-900 hover:underline">
                    {r.candidate_name}
                  </Link>
                  <div className="text-xs text-slate-500">{r.job_title} · {r.recommendation_label}</div>
                </div>
              </div>
              <ScorePill score={r.effective_score ?? r.overall_score} />
            </div>

            <p className="mt-4 text-sm text-slate-700 leading-relaxed">{r.ai_explanation}</p>

            <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-3 text-xs">
              <div className="rounded-lg bg-emerald-50/60 border border-emerald-100 p-3.5">
                <div className="font-semibold text-emerald-900 mb-1.5">Evidence & Strengths</div>
                <ul className="list-disc pl-4 space-y-1 text-emerald-950/80">
                  {r.strengths.map((s, i) => <li key={i}>{s}</li>)}
                </ul>
              </div>
              <div className="rounded-lg bg-amber-50/60 border border-amber-100 p-3.5">
                <div className="font-semibold text-amber-900 mb-1.5">Skill Gaps & Missing Items</div>
                <ul className="list-disc pl-4 space-y-1 text-amber-950/80">
                  {r.skill_gaps.length ? r.skill_gaps.map((s, i) => <li key={i}>{s}</li>) : <li>No critical gaps detected.</li>}
                </ul>
              </div>
              <div className="rounded-lg bg-slate-50 border border-slate-200 p-3.5">
                <div className="font-semibold text-navy-900 mb-1.5">Uncertain / Verify Manually</div>
                <ul className="list-disc pl-4 space-y-1 text-slate-700">
                  {[...r.uncertain_information, ...r.recruiter_verification_areas].slice(0, 4).map((s, i) => <li key={i}>{s}</li>)}
                </ul>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
