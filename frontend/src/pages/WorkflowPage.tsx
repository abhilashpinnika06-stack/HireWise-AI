import React, { useEffect, useState } from 'react';
import { CheckCircle2, Clock, Play, ShieldAlert } from 'lucide-react';
import api, { getErrorMessage } from '../services/api';
import type { AIWorkflow, Candidate, Job } from '../types';
import { ErrorBanner, LoadingState, PageHeader, StatusBadge } from '../components/UI';

const PIPELINE_NODES = [
  { id: 'resume_analysis', label: '1. Resume Analysis' },
  { id: 'job_description_analysis', label: '2. JD Analysis' },
  { id: 'candidate_matching', label: '3. Matching' },
  { id: 'candidate_evaluation', label: '4. Evaluation' },
  { id: 'human_recruiter_review', label: '5. Human Gate' },
  { id: 'interview_assistant', label: '6. Interview Asst.' },
  { id: 'recruitment_report', label: '7. Report' },
];

export const WorkflowPage: React.FC = () => {
  const [workflows, setWorkflows] = useState<AIWorkflow[]>([]);
  const [candidates, setCandidates] = useState<Candidate[]>([]);
  const [jobs, setJobs] = useState<Job[]>([]);
  const [candId, setCandId] = useState('');
  const [jobId, setJobId] = useState('');
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  const load = async () => {
    setLoading(true);
    try {
      const [wRes, cRes, jRes] = await Promise.all([
        api.get('/workflows'),
        api.get('/candidates'),
        api.get('/jobs'),
      ]);
      setWorkflows(wRes.data.data || []);
      const cList: Candidate[] = cRes.data.data || [];
      const jList: Job[] = jRes.data.data || [];
      setCandidates(cList);
      setJobs(jList);
      if (!candId && cList.length) {
        setCandId(cList[0].id);
        setJobId(cList[0].job_id || jList[0]?.id || '');
      }
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, []);

  const handleRun = async () => {
    if (!candId || !jobId) return setError('Select both a candidate and job opening.');
    setBusy(true);
    setError('');
    try {
      await api.post('/workflows/run', { candidate_id: candId, job_id: jobId });
      await load();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  const handleApprove = async (wfId: string) => {
    setBusy(true);
    setError('');
    try {
      await api.post(`/workflows/${wfId}/approve`);
      await load();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  if (loading) return <LoadingState label="Loading LangGraph workflows…" />;

  return (
    <div>
      <PageHeader
        title="LangGraph Multi-Agent Workflow"
        subtitle="6 specialized agents with shared state, result caching, conditional routing, and mandatory human approval."
      />

      {error && <div className="mb-4"><ErrorBanner message={error} /></div>}

      {/* Visual pipeline diagram */}
      <div className="hw-card p-5 mb-6 overflow-x-auto">
        <div className="text-xs font-semibold uppercase tracking-wide text-slate-500 mb-3">StateGraph Orchestration Flow</div>
        <div className="flex items-center gap-2 min-w-[760px]">
          {PIPELINE_NODES.map((n, i) => (
            <React.Fragment key={n.id}>
              <div className={`flex-1 rounded-lg border px-3 py-2.5 text-center text-xs font-semibold ${
                n.id === 'human_recruiter_review'
                  ? 'border-amber-300 bg-amber-50 text-amber-900'
                  : 'border-navy-200 bg-navy-50 text-navy-900'
              }`}>
                {n.label}
              </div>
              {i < PIPELINE_NODES.length - 1 && <span className="text-slate-400 font-bold">→</span>}
            </React.Fragment>
          ))}
        </div>
      </div>

      {/* Trigger form */}
      <div className="hw-card p-5 mb-6 grid grid-cols-1 gap-4 md:grid-cols-4 items-end">
        <div>
          <label className="hw-label">Candidate</label>
          <select className="hw-input" value={candId} onChange={(e) => {
            setCandId(e.target.value);
            const c = candidates.find((x) => x.id === e.target.value);
            if (c?.job_id) setJobId(c.job_id);
          }}>
            {candidates.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
        </div>
        <div className="md:col-span-2">
          <label className="hw-label">Job Opening</label>
          <select className="hw-input" value={jobId} onChange={(e) => setJobId(e.target.value)}>
            {jobs.map((j) => <option key={j.id} value={j.id}>{j.title}</option>)}
          </select>
        </div>
        <button id="run-workflow-btn" onClick={handleRun} disabled={busy} className="hw-btn-primary">
          <Play className="h-4 w-4" /> Run Workflow
        </button>
      </div>

      {/* Workflow runs */}
      <div className="space-y-5">
        {workflows.map((wf) => (
          <div key={wf.id} className="hw-card p-6">
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-4">
              <div>
                <h3 className="text-base font-semibold text-navy-900">
                  {wf.candidate_name} → {wf.job_title}
                </h3>
                <p className="text-xs text-slate-500">
                  Workflow ID: {wf.id} · Cache reused: {wf.reused_cache ? 'Yes (saved Gemini calls)' : 'No'}
                </p>
              </div>
              <div className="flex items-center gap-3">
                <StatusBadge status={wf.status} />
                {wf.status === 'awaiting_human_approval' && (
                  <button
                    onClick={() => handleApprove(wf.id)}
                    disabled={busy}
                    className="hw-btn-primary py-1.5 text-xs"
                  >
                    Approve & Continue Pipeline
                  </button>
                )}
              </div>
            </div>

            <div className="mt-4 space-y-2.5">
              {wf.steps.map((step, i) => (
                <div key={`${wf.id}-${i}`} className="flex items-start gap-3 rounded-lg border border-slate-100 bg-slate-50/70 px-4 py-2.5">
                  {step.status === 'completed' ? (
                    <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600" />
                  ) : step.status === 'paused' ? (
                    <Clock className="mt-0.5 h-4 w-4 shrink-0 text-amber-600" />
                  ) : (
                    <ShieldAlert className="mt-0.5 h-4 w-4 shrink-0 text-red-600" />
                  )}
                  <div className="flex-1 min-w-0">
                    <div className="text-xs font-semibold text-navy-900">{step.agent}</div>
                    <div className="text-xs text-slate-600">{step.summary}</div>
                  </div>
                  <div className="text-[11px] text-slate-400 shrink-0">
                    {new Date(step.timestamp).toLocaleTimeString()}
                  </div>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
