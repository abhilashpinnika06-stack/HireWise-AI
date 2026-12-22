import React, { useEffect, useState } from 'react';
import { RefreshCw, Sparkles } from 'lucide-react';
import api, { getErrorMessage } from '../services/api';
import type { Candidate } from '../types';
import { ErrorBanner, LoadingState, PageHeader } from '../components/UI';

export const AIAnalysisPage: React.FC = () => {
  const [candidates, setCandidates] = useState<Candidate[]>([]);
  const [selectedId, setSelectedId] = useState('');
  const [model, setModel] = useState('gemini-2.0-flash');
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');

  const load = async () => {
    setLoading(true);
    try {
      const res = await api.get('/candidates');
      const list: Candidate[] = res.data.data || [];
      setCandidates(list);
      if (list.length && !selectedId) setSelectedId(list[0].id);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, []);

  const selected = candidates.find((c) => c.id === selectedId);

  const handleAnalyze = async () => {
    if (!selectedId) return;
    setRunning(true);
    setError('');
    setNotice('');
    try {
      const res = await api.post(`/candidates/${selectedId}/analyze`, { model });
      setNotice(res.data.message || 'Analysis completed.');
      await load();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setRunning(false);
    }
  };

  if (loading) return <LoadingState label="Loading AI analysis workspace…" />;

  return (
    <div>
      <PageHeader
        title="Gemini AI Resume Analysis"
        subtitle="Inspect Pydantic-validated structured JSON extracted from candidate resumes with configurable model selection."
      />

      {error && <div className="mb-4"><ErrorBanner message={error} /></div>}
      {notice && <div className="mb-4 rounded-xl border border-sky-200 bg-sky-50 px-4 py-3 text-sm text-sky-900">{notice}</div>}

      <div className="hw-card p-5 mb-6 grid grid-cols-1 gap-4 md:grid-cols-4 items-end">
        <div className="md:col-span-2">
          <label className="hw-label">Select Candidate</label>
          <select className="hw-input" value={selectedId} onChange={(e) => setSelectedId(e.target.value)}>
            {candidates.map((c) => <option key={c.id} value={c.id}>{c.name} ({c.parsed_resume?.ai_provider})</option>)}
          </select>
        </div>
        <div>
          <label className="hw-label">Gemini Model</label>
          <select className="hw-input" value={model} onChange={(e) => setModel(e.target.value)}>
            <option value="gemini-2.0-flash">gemini-2.0-flash</option>
            <option value="gemini-2.5-flash">gemini-2.5-flash</option>
            <option value="gemini-2.5-pro">gemini-2.5-pro</option>
          </select>
        </div>
        <button onClick={handleAnalyze} disabled={running} className="hw-btn-primary">
          <RefreshCw className={`h-4 w-4 ${running ? 'animate-spin' : ''}`} /> {running ? 'Analyzing…' : 'Run Re-Analysis'}
        </button>
      </div>

      {selected && (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <div className="hw-card p-6 space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-base font-semibold text-navy-900 flex items-center gap-2">
                <Sparkles className="h-4 w-4 text-navy-700" /> Structured Profile Summary
              </h2>
              <span className="hw-badge bg-navy-50 text-navy-800 border border-navy-100">
                {selected.parsed_resume?.ai_provider} · {selected.parsed_resume?.model_name}
              </span>
            </div>
            <p className="text-sm text-slate-700">{selected.parsed_resume?.professional_summary}</p>
            <div className="text-xs text-slate-600 space-y-2">
              <div><strong>Technical Skills:</strong> {selected.parsed_resume?.technical_skills?.join(', ') || 'None extracted'}</div>
              <div><strong>Total Experience:</strong> {selected.parsed_resume?.total_experience_years ?? 'Not specified'} yrs</div>
              <div><strong>Certifications:</strong> {selected.parsed_resume?.certifications?.join(', ') || 'None listed'}</div>
              <div><strong>Achievements:</strong> {selected.parsed_resume?.achievements?.join('; ') || 'None listed'}</div>
              <div>
                <strong>Missing / Uncertain Fields:</strong>{' '}
                {selected.parsed_resume?.missing_or_uncertain_fields?.length
                  ? selected.parsed_resume.missing_or_uncertain_fields.join(', ')
                  : 'All core sections present'}
              </div>
            </div>
          </div>

          <div className="hw-card p-6">
            <h2 className="text-base font-semibold text-navy-900 mb-3">Validated Pydantic JSON Output</h2>
            <pre className="max-h-[420px] overflow-auto rounded-lg bg-navy-950 p-4 text-xs leading-relaxed text-slate-100">
              {JSON.stringify(selected.parsed_resume, null, 2)}
            </pre>
          </div>
        </div>
      )}
    </div>
  );
};
