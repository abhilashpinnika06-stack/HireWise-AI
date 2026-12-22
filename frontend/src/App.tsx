import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import { AppLayout } from './components/Layout';
import { LoadingState } from './components/UI';
import { LandingPage } from './pages/LandingPage';
import { LoginPage } from './pages/LoginPage';
import { RegisterPage } from './pages/RegisterPage';
import { DashboardPage } from './pages/DashboardPage';
import { JobsPage } from './pages/JobsPage';
import { ScreeningPage } from './pages/ScreeningPage';
import { CandidatesPage } from './pages/CandidatesPage';
import { CandidateProfilePage } from './pages/CandidateProfilePage';
import { ComparePage } from './pages/ComparePage';
import { AIAnalysisPage } from './pages/AIAnalysisPage';
import { WorkflowPage } from './pages/WorkflowPage';
import { ExplainabilityPage } from './pages/ExplainabilityPage';
import { FairnessPage } from './pages/FairnessPage';
import { AnalyticsPage } from './pages/AnalyticsPage';
import { InterviewAssistantPage } from './pages/InterviewAssistantPage';
import { ReportsPage } from './pages/ReportsPage';
import { SettingsPage } from './pages/SettingsPage';

const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { user, loading } = useAuth();
  if (loading) return <div className="min-h-screen flex items-center justify-center"><LoadingState label="Verifying session…" /></div>;
  if (!user) return <Navigate to="/login" replace />;
  return <>{children}</>;
};

export const App: React.FC = () => (
  <AuthProvider>
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />

        <Route
          element={
            <ProtectedRoute>
              <AppLayout />
            </ProtectedRoute>
          }
        >
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/jobs" element={<JobsPage />} />
          <Route path="/screening" element={<ScreeningPage />} />
          <Route path="/candidates" element={<CandidatesPage />} />
          <Route path="/candidates/:id" element={<CandidateProfilePage />} />
          <Route path="/compare" element={<ComparePage />} />
          <Route path="/ai-analysis" element={<AIAnalysisPage />} />
          <Route path="/workflow" element={<WorkflowPage />} />
          <Route path="/explainability" element={<ExplainabilityPage />} />
          <Route path="/fairness" element={<FairnessPage />} />
          <Route path="/analytics" element={<AnalyticsPage />} />
          <Route path="/interviews" element={<InterviewAssistantPage />} />
          <Route path="/reports" element={<ReportsPage />} />
          <Route path="/settings" element={<SettingsPage />} />
        </Route>

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  </AuthProvider>
);

export default App;
