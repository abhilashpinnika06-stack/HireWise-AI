import React, { useEffect, useState } from 'react';
import { Database, Lock, Server, Sliders } from 'lucide-react';
import api, { getErrorMessage } from '../services/api';
import { ErrorBanner, LoadingState, PageHeader } from '../components/UI';

interface SystemSettings {
  gemini_configured: boolean;
  gemini_model: string;
  storage_mode: string;
  max_upload_mb: number;
  allowed_extensions: string[];
  scoring_weights: Record<string, number>;
}

export const SettingsPage: React.FC = () => {
  const [settings, setSettings] = useState<SystemSettings | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    api.get('/settings')
      .then((res) => setSettings(res.data.data))
      .catch((err) => setError(getErrorMessage(err)))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingState label="Checking system configuration…" />;
  if (error) return <ErrorBanner message={error} />;
  if (!settings) return null;

  return (
    <div>
      <PageHeader
        title="Platform Settings & Health"
        subtitle="Backend AI provider status, database connectivity, illustrative scoring weights, and security posture."
      />

      <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
        <div className="hw-card p-6 space-y-3">
          <div className="flex items-center gap-2 text-base font-semibold text-navy-900">
            <Server className="h-4 w-4 text-navy-700" /> AI & Extraction Configuration
          </div>
          <div className="text-sm text-slate-700 flex justify-between border-b border-slate-100 pb-2">
            <span>Google Gemini API Key</span>
            <span className={`hw-badge ${settings.gemini_configured ? 'bg-emerald-50 text-emerald-700 border border-emerald-200' : 'bg-amber-50 text-amber-700 border border-amber-200'}`}>
              {settings.gemini_configured ? 'Configured (Live)' : 'Not set (Local NLP fallback)'}
            </span>
          </div>
          <div className="text-sm text-slate-700 flex justify-between border-b border-slate-100 pb-2">
            <span>Default Gemini Model</span>
            <span className="font-mono text-xs">{settings.gemini_model}</span>
          </div>
          <div className="text-sm text-slate-700 flex justify-between">
            <span>Upload Limit & Formats</span>
            <span className="text-xs font-medium">{settings.max_upload_mb} MB · {settings.allowed_extensions.join(', ').toUpperCase()}</span>
          </div>
        </div>

        <div className="hw-card p-6 space-y-3">
          <div className="flex items-center gap-2 text-base font-semibold text-navy-900">
            <Database className="h-4 w-4 text-navy-700" /> Database & Storage Mode
          </div>
          <div className="text-sm text-slate-700 flex justify-between border-b border-slate-100 pb-2">
            <span>Active Repository</span>
            <span className={`hw-badge ${settings.storage_mode === 'firestore' ? 'bg-emerald-50 text-emerald-700 border border-emerald-200' : 'bg-sky-50 text-sky-700 border border-sky-200'}`}>
              {settings.storage_mode === 'firestore' ? 'Firebase Firestore' : 'Persistent Local Store'}
            </span>
          </div>
          <p className="text-xs text-slate-500">
            Set <code>FIREBASE_CREDENTIALS_PATH</code> and <code>GEMINI_API_KEY</code> in <code>backend/.env</code> to activate live cloud Firestore and Gemini API calls.
          </p>
        </div>

        <div className="hw-card p-6">
          <div className="flex items-center gap-2 text-base font-semibold text-navy-900 mb-3">
            <Sliders className="h-4 w-4 text-navy-700" /> Configurable Illustrative Scoring Weights
          </div>
          <div className="space-y-2 text-sm">
            {Object.entries(settings.scoring_weights).map(([k, v]) => (
              <div key={k} className="flex justify-between border-b border-slate-100 pb-1.5 last:border-0">
                <span className="capitalize text-slate-600">{k.replace(/_/g, ' ')}</span>
                <span className="font-semibold text-navy-900">{v}%</span>
              </div>
            ))}
          </div>
        </div>

        <div className="hw-card p-6 space-y-2 text-sm text-slate-700">
          <div className="flex items-center gap-2 text-base font-semibold text-navy-900 mb-2">
            <Lock className="h-4 w-4 text-navy-700" /> Security Controls Active
          </div>
          <ul className="list-disc pl-5 text-xs space-y-1.5 text-slate-600">
            <li>API keys and Firebase service account credentials remain strictly server-side.</li>
            <li>Uploaded resumes receive UUID server-side filenames and are never executed.</li>
            <li>Rate limiting, CORS allowlist, and HTTP security headers are enforced.</li>
            <li>Firestore security rules restrict access to authenticated recruiters.</li>
          </ul>
        </div>
      </div>
    </div>
  );
};
