import React, { useEffect, useState } from 'react';
import { CheckCircle2, Sparkles } from 'lucide-react';
import api, { getErrorMessage } from '../services/api';
import type { Candidate, InterviewPack, InterviewQuestion } from '../types';
import { ErrorBanner, LoadingState, PageHeader } from '../components/UI';

const QuestionGroup: React.FC<{ title: string; items: InterviewQuestion[] }> = ({ title, items }) => (
  <div>
    <h3 className="text-sm font-semibold text-navy-900 mb-2">{title}</h3>
    <div className="space-y-2.5">
      {items.map((q, i) => (
        <div key={i} className="rounded-lg border border-slate-200 bg-slate-50/60 p-4">
          <div className="flex items-start justify-between gap-3">
            <p className="text-sm font-medium text-slate-900">{q.question}</p>
            <span className="hw-badge bg-white border border-slate-200 text-slate-600 shrink-0">{q.difficulty}</span>
          </div>
          <p className="mt-1.5 text-xs text-slate-600"><strong>Intent:</strong> {q.intent}</p>
          <ul className="mt-1.5 list-disc pl-4 text-xs text-slate-500">
            {q.evaluation_criteria.map((c, j) => <li key={j}>{c}</li>)}
          </ul>
        </div>
      ))}
    </div>
  </div>
);

export const InterviewAssistantPage: React.FC = () => {
  const [packs, setPacks] = useState<InterviewPack[]>([]);
  const [candidates, setCandidates] = useState<Candidate[]>([]);
  const [selectedCand, setSelectedCand] = useState('');
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState('');

  const load = async () => {
    setLoading(true);
    try {
      const [pRes, cRes] = await Promise.all([api.get('/interviews'), api.get('/candidates')]);
      setPacks(pRes.data.data || []);
      const cList: Candidate[] = cRes.data.data || [];
      setCandidates(cList);
      if (!selectedCand && cList.length) setSelectedCand(cList[0].id);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, []);

  const handleGenerate = async () => {
    if (!selectedCand) return;
    setGenerating(true);
    setError('');
    try {
      await api.post('/interviews/generate', { candidate_id: selectedCand });
      await load();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setGenerating(false);
    }
  };

  const handleApprove = async (id: string) => {
    try {
      await api.post(`/interviews/${id}/approve`);
      await load();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  };

  if (loading) return <LoadingState label="Loading interview guides…" />;

  return (
    <div>
      <PageHeader
        title="Interview Assistant"
        subtitle="Generate tailored technical, HR, project, and role-specific questions with rubrics. Recruiter approval required."
      />

      {error && <div className="mb-4"><ErrorBanner message={error} /></div>}

      <div className="hw-card p-5 mb-6 flex flex-col gap-3 sm:flex-row sm:items-end">
        <div className="flex-1">
          <label className="hw-label">Select Candidate</label>
          <select className="hw-input" value={selectedCand} onChange={(e) => setSelectedCand(e.target.value)}>
            {candidates.map((c) => <option key={c.id} value={c.id}>{c.name} — {c.job_title}</option>)}
          </select>
        </div>
        <button id="generate-interview-btn" onClick={handleGenerate} disabled={generating} className="hw-btn-primary">
          <Sparkles className="h-4 w-4" /> {generating ? 'Generating…' : 'Generate Interview Pack'}
        </button>
      </div>

      <div className="space-y-6">
        {packs.map((pack) => (
          <div key={pack.id} className="hw-card p-6 space-y-5">
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-4">
              <div>
                <h2 className="text-base font-semibold text-navy-900">{pack.candidate_name} — {pack.job_title}</h2>
                <p className="text-xs text-slate-500">Provider: {pack.ai_provider}</p>
              </div>
              {pack.approved ? (
                <span className="hw-badge bg-emerald-50 text-emerald-700 border border-emerald-200 px-3 py-1">
                  <CheckCircle2 className="h-3.5 w-3.5" /> Approved by Recruiter
                </span>
              ) : (
                <button onClick={() => handleApprove(pack.id)} className="hw-btn-primary py-1.5 text-xs">
                  Approve Interview Guide
                </button>
              )}
            </div>

            <QuestionGroup title="Technical Questions" items={pack.technical_questions} />
            <QuestionGroup title="Project Deep-Dive Questions" items={pack.project_questions} />
            <QuestionGroup title="Role-Specific Questions" items={pack.role_specific_questions} />
            <QuestionGroup title="HR & Collaboration Questions" items={pack.hr_questions} />

            <div className="rounded-lg bg-navy-50 border border-navy-100 p-4">
              <div className="text-xs font-semibold uppercase tracking-wide text-navy-800 mb-1.5">Evaluation Rubric</div>
              <ul className="list-disc pl-4 text-xs text-slate-700 space-y-1">
                {pack.overall_evaluation_rubric.map((r, i) => <li key={i}>{r}</li>)}
              </ul>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
