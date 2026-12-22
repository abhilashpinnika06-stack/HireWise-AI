import React, { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import {
  ArrowLeft,
  CheckCircle2,
  Download,
  GitBranch,
  Mail,
  Phone,
  ShieldCheck,
  Trash2,
} from 'lucide-react';
import api, { downloadReport, getErrorMessage } from '../services/api';
import type { Candidate } from '../types';
import { ErrorBanner, LoadingState, PageHeader, ScorePill, StatusBadge } from '../components/UI';

export const CandidateProfilePage: React.FC = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [cand, setCand] = useState<Candidate | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [overrideScore, setOverrideScore] = useState('');
  const [overrideReason, setOverrideReason] = useState('');
  const [overrideNotes, setOverrideNotes] = useState('');
  const [message, setMessage] = useState('');

  const load = async () => {
    setLoading(true);
    try {
      const res = await api.get(`/candidates/${id}`);
      setCand(res.data.data);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, [id]);

  const handleStatusChange = async (status: string) => {
    if (!cand) return;
    await api.patch(`/candidates/${cand.id}/status`, { status });
    setMessage(`Candidate marked as ${status.replace(/_/g, ' ')}.`);
    await load();
  };

  const handleStartWorkflow = async () => {
    if (!cand?.job_id) return setError('Assign this candidate to a job first.');
    try {
      await api.post('/workflows/run', { candidate_id: cand.id, job_id: cand.job_id });
      navigate('/workflow');
    } catch (err) {
      setError(getErrorMessage(err));
    }
  };

  const handleCorrection = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!cand?.screening?.id) return;
    try {
      await api.post(`/screening/${cand.screening.id}/correction`, {
        override_score: overrideScore ? Number(overrideScore) : null,
        notes: overrideNotes,
        reason: overrideReason,
      });
      setOverrideReason('');
      setOverrideNotes('');
      setOverrideScore('');
      setMessage('Recruiter correction saved to audit history.');
      await load();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  };

  const handleDelete = async () => {
    if (!cand || !window.confirm(`Delete candidate record "${cand.name}"?`)) return;
    await api.delete(`/candidates/${cand.id}`);
    navigate('/candidates');
  };

  if (loading) return <LoadingState label="Loading candidate profile…" />;
  if (error && !cand) return <ErrorBanner message={error} onRetry={load} />;
  if (!cand) return null;

  const pr = cand.parsed_resume;
  const scr = cand.screening;
  const effectiveScore = scr?.recruiter_override_score ?? scr?.overall_score ?? 0;

  return (
    <div>
      <Link to="/candidates" className="mb-3 inline-flex items-center gap-1.5 text-xs font-medium text-slate-500 hover:text-navy-900">
        <ArrowLeft className="h-3.5 w-3.5" /> Back to Candidates
      </Link>

      <PageHeader
        title={cand.name}
        subtitle={`${cand.job?.title || 'Unassigned Role'} · Source: ${cand.source_filename || 'Uploaded Resume'}`}
        actions={
          <>
            <button onClick={() => downloadReport({ type: 'candidate_screening', format: 'pdf', candidate_id: cand.id })} className="hw-btn-secondary">
              <Download className="h-4 w-4" /> Export PDF
            </button>
            <button onClick={handleStartWorkflow} className="hw-btn-primary">
              <GitBranch className="h-4 w-4" /> Run Multi-Agent Workflow
            </button>
          </>
        }
      />

      {error && <div className="mb-4"><ErrorBanner message={error} /></div>}
      {message && <div className="mb-4 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-800 flex items-center gap-2"><CheckCircle2 className="h-4 w-4" />{message}</div>}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Left Column */}
        <div className="lg:col-span-2 space-y-6">
          <div className="hw-card p-6">
            <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-100 pb-4">
              <div className="flex flex-wrap items-center gap-4 text-sm text-slate-600">
                <span className="inline-flex items-center gap-1.5"><Mail className="h-4 w-4 text-navy-700" /> {cand.email || 'Not specified'}</span>
                <span className="inline-flex items-center gap-1.5"><Phone className="h-4 w-4 text-navy-700" /> {cand.phone || 'Not specified'}</span>
              </div>
              <div className="flex items-center gap-2">
                <StatusBadge status={cand.status} />
                {scr && <ScorePill score={effectiveScore} />}
              </div>
            </div>
            <p className="mt-4 text-sm leading-relaxed text-slate-700">{pr.professional_summary}</p>
            <div className="mt-4 flex flex-wrap gap-1.5">
              {pr.technical_skills.map((s) => (
                <span key={s} className="rounded-md bg-navy-50 border border-navy-100 px-2.5 py-1 text-xs font-medium text-navy-800">{s}</span>
              ))}
            </div>
          </div>

          {scr && (
            <div className="hw-card p-6">
              <h2 className="text-base font-semibold text-navy-900">Weighted Score Breakdown & Explainability</h2>
              <p className="mt-1 text-xs text-slate-500">Semantic similarity: <strong>{(scr.semantic_similarity * 100).toFixed(0)}%</strong> ({scr.embedding_backend})</p>

              <div className="mt-4 space-y-3">
                {[
                  { label: 'Required Skills', val: scr.score_breakdown.required_skills, max: scr.score_breakdown.weights_used?.required_skills || 40 },
                  { label: 'Relevant Experience', val: scr.score_breakdown.experience, max: scr.score_breakdown.weights_used?.experience || 25 },
                  { label: 'Education', val: scr.score_breakdown.education, max: scr.score_breakdown.weights_used?.education || 15 },
                  { label: 'Preferred Skills', val: scr.score_breakdown.preferred_skills, max: scr.score_breakdown.weights_used?.preferred_skills || 10 },
                  { label: 'Projects & Certifications', val: scr.score_breakdown.projects_certifications, max: scr.score_breakdown.weights_used?.projects_certifications || 10 },
                ].map((row) => {
                  const pct = Math.min(100, (row.val / Math.max(row.max, 1)) * 100);
                  return (
                    <div key={row.label}>
                      <div className="flex justify-between text-xs font-medium text-slate-700 mb-1">
                        <span>{row.label}</span>
                        <span>{row.val} / {row.max}</span>
                      </div>
                      <div className="h-2 w-full rounded-full bg-slate-100 overflow-hidden">
                        <div className="h-full bg-navy-800 rounded-full" style={{ width: `${pct}%` }} />
                      </div>
                    </div>
                  );
                })}
              </div>

              <div className="mt-5 rounded-lg bg-slate-50 border border-slate-200 p-4 text-sm text-slate-700">
                {scr.ai_explanation}
              </div>

              {scr.semantic_skill_matches?.length > 0 && (
                <div className="mt-4">
                  <div className="text-xs font-semibold uppercase tracking-wide text-slate-500 mb-2">Semantic Equivalences Matched</div>
                  <div className="flex flex-wrap gap-2">
                    {scr.semantic_skill_matches.map((m, i) => (
                      <span key={i} className="rounded-md bg-emerald-50 border border-emerald-200 px-2.5 py-1 text-xs text-emerald-800">
                        {m.required} ↔ {m.candidate}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              <div className="mt-5 grid grid-cols-1 gap-4 md:grid-cols-2">
                <div>
                  <div className="text-xs font-semibold uppercase tracking-wide text-emerald-700 mb-1.5">Evidence & Strengths</div>
                  <ul className="space-y-1 text-xs text-slate-700 list-disc pl-4">
                    {scr.evidence_quotes.map((q, i) => <li key={i}>{q}</li>)}
                  </ul>
                </div>
                <div>
                  <div className="text-xs font-semibold uppercase tracking-wide text-amber-700 mb-1.5">Verify During Review</div>
                  <ul className="space-y-1 text-xs text-slate-700 list-disc pl-4">
                    {scr.recruiter_verification_areas.length ? scr.recruiter_verification_areas.map((q, i) => <li key={i}>{q}</li>) : <li>No open verification flags.</li>}
                  </ul>
                </div>
              </div>
            </div>
          )}

          <div className="hw-card p-6 grid grid-cols-1 gap-6 md:grid-cols-2">
            <div>
              <h3 className="text-sm font-semibold text-navy-900 mb-2">Work Experience</h3>
              <div className="space-y-3">
                {pr.work_experience.length ? pr.work_experience.map((e, i) => (
                  <div key={i} className="text-xs border-l-2 border-navy-200 pl-3">
                    <div className="font-semibold text-slate-900">{e.title}</div>
                    <div className="text-slate-500">{e.company} {e.duration ? `· ${e.duration}` : ''}</div>
                  </div>
                )) : <p className="text-xs text-slate-400">Not specified in resume.</p>}
              </div>
            </div>
            <div>
              <h3 className="text-sm font-semibold text-navy-900 mb-2">Education & Projects</h3>
              <div className="space-y-2.5 text-xs">
                {pr.education.map((ed, i) => (
                  <div key={i}><strong className="text-slate-900">{ed.degree}</strong> — <span className="text-slate-600">{ed.institution} {ed.year ? `(${ed.year})` : ''}</span></div>
                ))}
                {pr.projects.map((p, i) => (
                  <div key={i} className="rounded-lg bg-slate-50 p-2.5 border border-slate-100">
                    <div className="font-semibold text-navy-900">{p.name}</div>
                    <div className="text-slate-600 mt-0.5">{p.description}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Right Column — Human Controls */}
        <div className="space-y-6">
          <div className="hw-card p-5">
            <h3 className="text-sm font-semibold text-navy-900">Human Recruiter Decision</h3>
            <p className="mt-1 text-xs text-slate-500">AI provides recommendations only. Control candidate status directly:</p>
            <div className="mt-3 grid grid-cols-2 gap-2">
              <button onClick={() => handleStatusChange('shortlisted')} className="hw-btn-primary text-xs py-2">Shortlist</button>
              <button onClick={() => handleStatusChange('interview_scheduled')} className="hw-btn-secondary text-xs py-2">Interview</button>
              <button onClick={() => handleStatusChange('on_hold')} className="hw-btn-secondary text-xs py-2">Hold</button>
              <button onClick={() => handleStatusChange('awaiting_review')} className="hw-btn-secondary text-xs py-2">Reset Review</button>
            </div>
          </div>

          {scr && (
            <form onSubmit={handleCorrection} className="hw-card p-5 space-y-3">
              <h3 className="text-sm font-semibold text-navy-900">Manual Score Correction</h3>
              <p className="text-xs text-slate-500">Override the AI score with a documented human rationale (saved to audit logs).</p>
              <div>
                <label className="hw-label">Override Score (0-100)</label>
                <input type="number" min="0" max="100" step="0.5" className="hw-input" value={overrideScore} onChange={(e) => setOverrideScore(e.target.value)} placeholder={`Current: ${effectiveScore}`} />
              </div>
              <div>
                <label className="hw-label">Reason (required)</label>
                <input className="hw-input" required value={overrideReason} onChange={(e) => setOverrideReason(e.target.value)} placeholder="e.g. Portfolio verified extra skills" />
              </div>
              <div>
                <label className="hw-label">Recruiter Notes</label>
                <textarea className="hw-input min-h-[70px]" value={overrideNotes} onChange={(e) => setOverrideNotes(e.target.value)} />
              </div>
              <button type="submit" className="hw-btn-primary w-full text-xs">Save Recruiter Correction</button>
            </form>
          )}

          {cand.fairness_audit && (
            <div className="hw-card p-5">
              <div className="flex items-center gap-2 text-sm font-semibold text-navy-900">
                <ShieldCheck className="h-4 w-4 text-emerald-600" /> Fairness Check
              </div>
              <p className="mt-2 text-xs text-slate-600">Status: <strong>{cand.fairness_audit.consistency_status}</strong></p>
              <p className="mt-1 text-xs text-slate-500">{cand.fairness_audit.notes}</p>
            </div>
          )}

          <button onClick={handleDelete} className="w-full inline-flex items-center justify-center gap-2 rounded-lg border border-red-200 bg-white px-4 py-2 text-xs font-medium text-red-700 hover:bg-red-50">
            <Trash2 className="h-3.5 w-3.5" /> Delete Candidate Record
          </button>
        </div>
      </div>
    </div>
  );
};
