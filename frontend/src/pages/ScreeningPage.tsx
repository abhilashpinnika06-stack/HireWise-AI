import React, { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { AlertCircle, CheckCircle2, FileText, Trash2, UploadCloud } from 'lucide-react';
import api, { getErrorMessage } from '../services/api';
import type { Job } from '../types';
import { ErrorBanner, PageHeader, ScorePill } from '../components/UI';

interface UploadResultItem {
  candidate: { id: string; name: string; source_filename?: string; page_count?: number; parsed_resume?: { ai_provider: string; technical_skills: string[] } };
  screening?: { overall_score: number; recommendation_label: string } | null;
  notice?: string | null;
}

export const ScreeningPage: React.FC = () => {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [selectedJobId, setSelectedJobId] = useState('');
  const [files, setFiles] = useState<File[]>([]);
  const [dragActive, setDragActive] = useState(false);
  const [progress, setProgress] = useState(0);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState('');
  const [processed, setProcessed] = useState<UploadResultItem[]>([]);
  const [fileErrors, setFileErrors] = useState<{ filename: string; error: string }[]>([]);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    api.get('/jobs').then((res) => {
      const list: Job[] = res.data.data || [];
      setJobs(list);
      if (list.length > 0) setSelectedJobId(list[0].id);
    }).catch((err) => setError(getErrorMessage(err)));
  }, []);

  const addFiles = (incoming: FileList | null) => {
    if (!incoming) return;
    const valid: File[] = [];
    const rejected: { filename: string; error: string }[] = [];
    Array.from(incoming).forEach((f) => {
      const ext = f.name.split('.').pop()?.toLowerCase();
      if (ext !== 'pdf' && ext !== 'docx') {
        rejected.push({ filename: f.name, error: 'Only PDF and DOCX files are supported.' });
      } else if (f.size > 10 * 1024 * 1024) {
        rejected.push({ filename: f.name, error: 'Exceeds 10 MB file size limit.' });
      } else if (f.size === 0) {
        rejected.push({ filename: f.name, error: 'File is empty (0 bytes).' });
      } else {
        valid.push(f);
      }
    });
    if (rejected.length) setFileErrors((prev) => [...prev, ...rejected]);
    setFiles((prev) => [...prev, ...valid]);
  };

  const handleUpload = async () => {
    if (files.length === 0) return setError('Select at least one PDF or DOCX resume to upload.');
    setUploading(true);
    setError('');
    setProgress(0);
    setFileErrors([]);

    const fd = new FormData();
    fd.append('job_id', selectedJobId);
    fd.append('auto_match', 'true');
    files.forEach((f) => fd.append('resumes', f));

    try {
      const res = await api.post('/candidates/upload', fd, {
        headers: { 'Content-Type': 'multipart/form-data' },
        onUploadProgress: (evt) => {
          if (evt.total) setProgress(Math.round((evt.loaded * 100) / evt.total));
        },
      });
      setProcessed(res.data.data.processed || []);
      setFileErrors(res.data.data.errors || []);
      setFiles([]);
      setProgress(100);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setUploading(false);
    }
  };

  return (
    <div>
      <PageHeader
        title="Resume Upload & Screening"
        subtitle="Upload multiple PDF or DOCX resumes for extraction (PyMuPDF / python-docx), AI parsing, and semantic matching."
      />

      {error && <div className="mb-4"><ErrorBanner message={error} /></div>}

      <div className="hw-card p-6">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-3 mb-5">
          <div className="md:col-span-2">
            <label htmlFor="target-job-select" className="hw-label">Target Job Opening for Screening</label>
            <select
              id="target-job-select"
              className="hw-input"
              value={selectedJobId}
              onChange={(e) => setSelectedJobId(e.target.value)}
            >
              <option value="">Parse only (do not match yet)</option>
              {jobs.map((j) => (
                <option key={j.id} value={j.id}>{j.title} — {j.department}</option>
              ))}
            </select>
          </div>
          <div className="flex items-end">
            <div className="w-full rounded-lg border border-slate-200 bg-navy-50 px-3.5 py-2.5 text-xs text-slate-600">
              Accepted: <strong>.pdf, .docx</strong> (max 10 MB each). Empty & corrupted files are safely rejected.
            </div>
          </div>
        </div>

        <div
          onDragOver={(e) => { e.preventDefault(); setDragActive(true); }}
          onDragLeave={() => setDragActive(false)}
          onDrop={(e) => { e.preventDefault(); setDragActive(false); addFiles(e.dataTransfer.files); }}
          onClick={() => inputRef.current?.click()}
          className={`cursor-pointer rounded-xl border-2 border-dashed p-10 text-center transition ${
            dragActive ? 'border-navy-700 bg-navy-50' : 'border-slate-300 bg-slatebg/60 hover:border-navy-500'
          }`}
        >
          <input
            ref={inputRef}
            id="resume-file-input"
            type="file"
            multiple
            accept=".pdf,.docx"
            className="hidden"
            onChange={(e) => addFiles(e.target.files)}
          />
          <UploadCloud className="mx-auto h-10 w-10 text-navy-700" />
          <p className="mt-3 text-sm font-semibold text-navy-900">Drag & drop resumes here, or click to browse</p>
          <p className="mt-1 text-xs text-slate-500">Supports multi-page PDF and DOCX files with unique server-side filenames</p>
        </div>

        {files.length > 0 && (
          <div className="mt-5 space-y-2">
            <div className="text-xs font-semibold uppercase tracking-wide text-slate-500">
              Ready to upload ({files.length})
            </div>
            {files.map((f, idx) => (
              <div key={`${f.name}-${idx}`} className="flex items-center justify-between rounded-lg border border-slate-200 bg-white px-4 py-2.5 text-sm">
                <div className="flex items-center gap-2.5 min-w-0">
                  <FileText className="h-4 w-4 text-navy-700 shrink-0" />
                  <span className="truncate font-medium text-slate-800">{f.name}</span>
                  <span className="text-xs text-slate-400 shrink-0">{(f.size / 1024).toFixed(1)} KB</span>
                </div>
                <button onClick={() => setFiles((prev) => prev.filter((_, i) => i !== idx))} className="text-slate-400 hover:text-red-600">
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            ))}

            {uploading && (
              <div className="pt-2">
                <div className="flex justify-between text-xs text-slate-600 mb-1">
                  <span>Uploading & running extraction pipeline…</span>
                  <span>{progress}%</span>
                </div>
                <div className="h-2 w-full rounded-full bg-slate-200 overflow-hidden">
                  <div className="h-full bg-navy-900 transition-all" style={{ width: `${progress}%` }} />
                </div>
              </div>
            )}

            <div className="pt-2 flex justify-end">
              <button id="process-resumes-btn" onClick={handleUpload} disabled={uploading} className="hw-btn-primary">
                {uploading ? 'Processing…' : `Upload & Screen ${files.length} Resume(s)`}
              </button>
            </div>
          </div>
        )}
      </div>

      {fileErrors.length > 0 && (
        <div className="mt-6 hw-card border-red-200 p-5">
          <h3 className="flex items-center gap-2 text-sm font-semibold text-red-800">
            <AlertCircle className="h-4 w-4" /> Files skipped or failed validation
          </h3>
          <ul className="mt-2 space-y-1 text-xs text-red-700">
            {fileErrors.map((e, i) => (
              <li key={i}><strong>{e.filename}:</strong> {e.error}</li>
            ))}
          </ul>
        </div>
      )}

      {processed.length > 0 && (
        <div className="mt-6 hw-card overflow-hidden">
          <div className="border-b border-slate-200 px-6 py-4 flex items-center gap-2">
            <CheckCircle2 className="h-5 w-5 text-emerald-600" />
            <h2 className="text-base font-semibold text-navy-900">Processed Results ({processed.length})</h2>
          </div>
          <div className="divide-y divide-slate-100">
            {processed.map((item) => (
              <div key={item.candidate.id} className="flex flex-col gap-3 px-6 py-4 sm:flex-row sm:items-center sm:justify-between">
                <div>
                  <div className="font-semibold text-navy-900">{item.candidate.name}</div>
                  <div className="text-xs text-slate-500">
                    {item.candidate.source_filename} · {item.candidate.page_count} page(s) ·{' '}
                    {item.candidate.parsed_resume?.technical_skills?.length || 0} skills · Provider:{' '}
                    {item.candidate.parsed_resume?.ai_provider}
                  </div>
                  {item.notice && <div className="mt-1 text-xs text-amber-700">{item.notice}</div>}
                </div>
                <div className="flex items-center gap-3">
                  {item.screening && <ScorePill score={item.screening.overall_score} />}
                  <Link to={`/candidates/${item.candidate.id}`} className="hw-btn-secondary py-1.5 text-xs">
                    Inspect Profile
                  </Link>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
