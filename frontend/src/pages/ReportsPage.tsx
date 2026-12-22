import React, { useEffect, useState } from 'react';
import { Download, FileSpreadsheet, FileText } from 'lucide-react';
import api, { downloadReport, getErrorMessage } from '../services/api';
import type { Job } from '../types';
import { ErrorBanner, PageHeader } from '../components/UI';

const REPORTS = [
  { id: 'candidate_screening', title: 'Candidate Screening Report', desc: 'Scores, matching skills, missing skills, and recruiter statuses across candidates.' },
  { id: 'candidate_comparison', title: 'Candidate Comparison Report', desc: 'Side-by-side comparison of evaluated applicants for hiring panel reviews.' },
  { id: 'job_recruitment', title: 'Job Recruitment Report', desc: 'Applicant breakdown and skill alignment scoped to your selected role.' },
  { id: 'ai_analysis', title: 'AI Analysis & Explainability Report', desc: 'Full AI rationale, experience/education alignment, and human verification notes.' },
];

export const ReportsPage: React.FC = () => {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [jobId, setJobId] = useState('');
  const [busyKey, setBusyKey] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    api.get('/jobs').then((res) => setJobs(res.data.data || [])).catch(() => {});
  }, []);

  const handleDownload = async (type: string, format: 'pdf' | 'csv') => {
    const key = `${type}_${format}`;
    setBusyKey(key);
    setError('');
    try {
      await downloadReport({ type, format, job_id: jobId || undefined });
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setBusyKey('');
    }
  };

  return (
    <div>
      <PageHeader
        title="Reports & Exports"
        subtitle="Generate audit-ready PDF reports and structured CSV exports for hiring managers."
      />

      {error && <div className="mb-4"><ErrorBanner message={error} /></div>}

      <div className="hw-card p-5 mb-6 max-w-md">
        <label className="hw-label">Filter by Job Opening (optional)</label>
        <select className="hw-input" value={jobId} onChange={(e) => setJobId(e.target.value)}>
          <option value="">All Job Openings</option>
          {jobs.map((j) => <option key={j.id} value={j.id}>{j.title}</option>)}
        </select>
      </div>

      <div className="grid grid-cols-1 gap-5 md:grid-cols-2">
        {REPORTS.map((r) => (
          <div key={r.id} className="hw-card p-6 flex flex-col">
            <div className="flex items-start gap-3">
              <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-navy-50 text-navy-800">
                <FileText className="h-5 w-5" />
              </div>
              <div>
                <h2 className="text-base font-semibold text-navy-900">{r.title}</h2>
                <p className="mt-1 text-sm text-slate-600">{r.desc}</p>
              </div>
            </div>
            <div className="mt-auto pt-5 flex flex-wrap gap-2.5">
              <button
                disabled={busyKey === `${r.id}_pdf`}
                onClick={() => handleDownload(r.id, 'pdf')}
                className="hw-btn-primary py-2 text-xs"
              >
                <Download className="h-3.5 w-3.5" /> {busyKey === `${r.id}_pdf` ? 'Building PDF…' : 'Export PDF'}
              </button>
              <button
                disabled={busyKey === `${r.id}_csv`}
                onClick={() => handleDownload(r.id, 'csv')}
                className="hw-btn-secondary py-2 text-xs"
              >
                <FileSpreadsheet className="h-3.5 w-3.5" /> {busyKey === `${r.id}_csv` ? 'Building CSV…' : 'Export CSV'}
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
