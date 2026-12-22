import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Briefcase, Pencil, Plus, Sparkles, Trash2, Users, X } from 'lucide-react';
import api, { getErrorMessage } from '../services/api';
import type { Job } from '../types';
import { ErrorBanner, LoadingState, PageHeader, StatusBadge } from '../components/UI';

const emptyForm = {
  title: '',
  department: 'Engineering',
  location: 'Hybrid',
  employment_type: 'Full-time',
  description: '',
  required_skills: '',
  preferred_skills: '',
  qualifications: '',
  min_experience_years: 2,
  status: 'open',
};

export const JobsPage: React.FC = () => {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showForm, setShowForm] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [form, setForm] = useState(emptyForm);
  const [saving, setSaving] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [notice, setNotice] = useState('');

  const load = async () => {
    setLoading(true);
    try {
      const res = await api.get('/jobs');
      setJobs(res.data.data);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, []);

  const openCreate = () => {
    setEditingId(null);
    setForm(emptyForm);
    setNotice('');
    setShowForm(true);
  };

  const openEdit = (job: Job) => {
    setEditingId(job.id);
    setForm({
      title: job.title,
      department: job.department,
      location: job.location,
      employment_type: job.employment_type,
      description: job.description,
      required_skills: job.required_skills.join(', '),
      preferred_skills: job.preferred_skills.join(', '),
      qualifications: job.qualifications.join('; '),
      min_experience_years: job.min_experience_years,
      status: job.status,
    });
    setNotice('');
    setShowForm(true);
  };

  const handleAnalyzeJD = async () => {
    if (form.description.trim().length < 15) {
      setError('Paste a full job description before running AI analysis.');
      return;
    }
    setAnalyzing(true);
    setError('');
    try {
      const res = await api.post('/jobs/analyze', { title: form.title, description: form.description });
      const d = res.data.data;
      setForm((prev) => ({
        ...prev,
        title: prev.title || d.job_title || '',
        required_skills: (d.required_skills || []).join(', '),
        preferred_skills: (d.preferred_skills || []).join(', '),
        qualifications: (d.qualifications || []).join('; '),
        min_experience_years: d.min_experience_years ?? prev.min_experience_years,
      }));
      setNotice(`JD analyzed via ${d.ai_provider}. Review and edit extracted skills before saving.`);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setAnalyzing(false);
    }
  };

  const splitList = (val: string, sep = ',') => val.split(sep).map((s) => s.trim()).filter(Boolean);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError('');
    const payload = {
      title: form.title.trim(),
      department: form.department.trim(),
      location: form.location.trim(),
      employment_type: form.employment_type,
      description: form.description.trim(),
      required_skills: splitList(form.required_skills),
      preferred_skills: splitList(form.preferred_skills),
      qualifications: splitList(form.qualifications, ';'),
      min_experience_years: Number(form.min_experience_years) || 0,
      status: form.status,
    };
    try {
      if (editingId) {
        await api.put(`/jobs/${editingId}`, payload);
      } else {
        await api.post('/jobs', payload);
      }
      setShowForm(false);
      await load();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (id: string, title: string) => {
    if (!window.confirm(`Delete job opening "${title}"?`)) return;
    try {
      await api.delete(`/jobs/${id}`);
      await load();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  };

  if (loading) return <LoadingState label="Loading job openings…" />;

  return (
    <div>
      <PageHeader
        title="Job Management"
        subtitle="Create job openings, extract structured requirements with Gemini, and inspect applicants."
        actions={
          <button id="create-job-btn" onClick={openCreate} className="hw-btn-primary">
            <Plus className="h-4 w-4" /> New Job Opening
          </button>
        }
      />

      {error && <div className="mb-4"><ErrorBanner message={error} onRetry={load} /></div>}

      {showForm && (
        <div className="mb-6 hw-card p-6 border-navy-200">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-semibold text-navy-900">
              {editingId ? 'Edit Job Opening' : 'Create Job Opening'}
            </h2>
            <button onClick={() => setShowForm(false)} className="text-slate-400 hover:text-slate-700">
              <X className="h-5 w-5" />
            </button>
          </div>

          {notice && (
            <div className="mb-4 rounded-lg border border-sky-200 bg-sky-50 px-3.5 py-2.5 text-xs text-sky-900">
              {notice}
            </div>
          )}

          <form onSubmit={handleSave} className="space-y-4">
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
              <div className="lg:col-span-2">
                <label className="hw-label">Job Title</label>
                <input className="hw-input" required value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} placeholder="e.g. Cloud Backend Engineer" />
              </div>
              <div>
                <label className="hw-label">Department</label>
                <input className="hw-input" value={form.department} onChange={(e) => setForm({ ...form, department: e.target.value })} />
              </div>
              <div>
                <label className="hw-label">Location</label>
                <input className="hw-input" value={form.location} onChange={(e) => setForm({ ...form, location: e.target.value })} />
              </div>
            </div>

            <div>
              <div className="flex items-center justify-between mb-1.5">
                <label className="hw-label mb-0">Job Description</label>
                <button type="button" onClick={handleAnalyzeJD} disabled={analyzing} className="inline-flex items-center gap-1.5 text-xs font-semibold text-navy-800 hover:text-navy-950">
                  <Sparkles className="h-3.5 w-3.5" /> {analyzing ? 'Analyzing…' : 'Analyze with AI'}
                </button>
              </div>
              <textarea className="hw-input min-h-[110px]" required value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} placeholder="Paste full role summary, responsibilities, and requirements…" />
            </div>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div>
                <label className="hw-label">Required Skills (comma-separated)</label>
                <input className="hw-input" value={form.required_skills} onChange={(e) => setForm({ ...form, required_skills: e.target.value })} placeholder="Python, Flask, REST APIs, SQL" />
              </div>
              <div>
                <label className="hw-label">Preferred Skills (comma-separated)</label>
                <input className="hw-input" value={form.preferred_skills} onChange={(e) => setForm({ ...form, preferred_skills: e.target.value })} placeholder="Docker, Google Cloud, Firebase" />
              </div>
            </div>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
              <div className="sm:col-span-2">
                <label className="hw-label">Qualifications (semicolon-separated)</label>
                <input className="hw-input" value={form.qualifications} onChange={(e) => setForm({ ...form, qualifications: e.target.value })} placeholder="B.Tech / BS in Computer Science" />
              </div>
              <div>
                <label className="hw-label">Min Experience (Years)</label>
                <input type="number" step="0.5" min="0" className="hw-input" value={form.min_experience_years} onChange={(e) => setForm({ ...form, min_experience_years: Number(e.target.value) })} />
              </div>
            </div>

            <div className="flex justify-end gap-2.5 pt-2">
              <button type="button" onClick={() => setShowForm(false)} className="hw-btn-secondary">Cancel</button>
              <button type="submit" disabled={saving} className="hw-btn-primary">{saving ? 'Saving…' : 'Save Job Opening'}</button>
            </div>
          </form>
        </div>
      )}

      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
        {jobs.map((job) => (
          <div key={job.id} className="hw-card p-6 flex flex-col">
            <div className="flex items-start justify-between gap-3">
              <div>
                <div className="flex items-center gap-2.5">
                  <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-navy-50 text-navy-800">
                    <Briefcase className="h-4 w-4" />
                  </div>
                  <div>
                    <h3 className="text-base font-semibold text-navy-900">{job.title}</h3>
                    <p className="text-xs text-slate-500">{job.department} · {job.location} · {job.min_experience_years}+ yrs</p>
                  </div>
                </div>
              </div>
              <StatusBadge status={job.status} />
            </div>

            <p className="mt-3 text-sm text-slate-600 line-clamp-2">{job.description}</p>

            <div className="mt-4 flex flex-wrap gap-1.5">
              {job.required_skills.map((sk) => (
                <span key={sk} className="rounded-md bg-navy-50 border border-navy-100 px-2 py-0.5 text-xs font-medium text-navy-800">
                  {sk}
                </span>
              ))}
              {job.preferred_skills.slice(0, 3).map((sk) => (
                <span key={sk} className="rounded-md bg-slate-100 px-2 py-0.5 text-xs text-slate-600">
                  {sk}
                </span>
              ))}
            </div>

            <div className="mt-auto pt-5 flex items-center justify-between border-t border-slate-100 text-xs">
              <div className="flex items-center gap-4 text-slate-600">
                <span className="inline-flex items-center gap-1 font-medium">
                  <Users className="h-3.5 w-3.5" /> {job.applicant_count ?? 0} applicants
                </span>
                <span>Avg: <strong>{job.avg_score ?? 0}/100</strong></span>
              </div>
              <div className="flex items-center gap-2">
                <Link to={`/candidates?job_id=${job.id}`} className="font-medium text-navy-800 hover:underline mr-2">
                  View Applicants
                </Link>
                <button onClick={() => openEdit(job)} className="rounded-md p-1.5 text-slate-500 hover:bg-slate-100 hover:text-navy-900" aria-label="Edit job">
                  <Pencil className="h-4 w-4" />
                </button>
                <button onClick={() => handleDelete(job.id, job.title)} className="rounded-md p-1.5 text-slate-500 hover:bg-red-50 hover:text-red-700" aria-label="Delete job">
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
