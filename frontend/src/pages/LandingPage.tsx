import React from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  CheckCircle2,
  FileSearch,
  GitBranch,
  Lightbulb,
  Scale,
  ShieldCheck,
  Sparkles,
} from 'lucide-react';
import heroVisual from '../assets/hero-visual.jpg';
import { BrandLogo } from '../components/UI';

const FEATURES = [
  {
    icon: FileSearch,
    title: 'Multi-Format Resume Intelligence',
    desc: 'Drag-and-drop PDF and DOCX batches with PyMuPDF & python-docx extraction, empty/corrupted detection, and zero invented fields.',
  },
  {
    icon: Sparkles,
    title: 'Semantic Candidate Matching',
    desc: 'Understands JS ↔ JavaScript, ML ↔ Machine Learning, NLP ↔ Natural Language Processing, and React ↔ React.js with configurable weights.',
  },
  {
    icon: GitBranch,
    title: 'LangGraph 6-Agent Workflow',
    desc: 'Stateful multi-agent orchestration with result caching and a mandatory human recruiter approval gate before interview packs and reports.',
  },
  {
    icon: Lightbulb,
    title: 'Explainable AI Scoring',
    desc: 'Shows exact score breakdowns, matching evidence quotes, skill gaps, and uncertain information flagged for recruiter verification.',
  },
  {
    icon: Scale,
    title: 'Responsible AI & Fairness Checks',
    desc: 'Excludes sensitive attributes from scoring, detects unsupported claims, and keeps every override logged in an immutable audit trail.',
  },
  {
    icon: ShieldCheck,
    title: 'Interview Packs & Exports',
    desc: 'Generates technical, HR, project, and role-specific interview questions with rubrics, plus downloadable PDF and CSV reports.',
  },
];

const STEPS = [
  { num: '01', title: 'Create Job Opening', desc: 'Define requirements or parse any job description using Gemini structured analysis.' },
  { num: '02', title: 'Upload Resumes', desc: 'Process multiple PDF and DOCX resumes safely with server-side validation.' },
  { num: '03', title: 'Semantic Match & Audit', desc: 'Score candidates across skills, experience, education, and projects with explainability.' },
  { num: '04', title: 'Human Review & Decide', desc: 'Recruiters verify gaps, approve workflows, shortlist talent, and export reports.' },
];

export const LandingPage: React.FC = () => (
  <div className="min-h-screen bg-slatebg text-slate-900">
    {/* Navbar */}
    <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/95 backdrop-blur">
      <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
        <BrandLogo />
        <nav className="hidden md:flex items-center gap-8 text-sm font-medium text-slate-600">
          <a href="#features" className="hover:text-navy-900 transition">Features</a>
          <a href="#how-it-works" className="hover:text-navy-900 transition">How It Works</a>
          <a href="#responsible-ai" className="hover:text-navy-900 transition">Responsible AI</a>
        </nav>
        <div className="flex items-center gap-3">
          <Link to="/login" className="hw-btn-secondary py-2">Sign In</Link>
          <Link to="/register" className="hw-btn-primary py-2">Get Started</Link>
        </div>
      </div>
    </header>

    {/* Hero */}
    <section className="mx-auto max-w-7xl px-4 py-14 sm:px-6 lg:px-8 lg:py-20">
      <div className="grid grid-cols-1 items-center gap-12 lg:grid-cols-12">
        <div className="lg:col-span-5">
          <h1 className="text-4xl font-bold tracking-tight text-navy-900 sm:text-5xl leading-[1.1]">
            Smarter Recruitment. Better Decisions.
          </h1>
          <p className="mt-5 text-base leading-relaxed text-slate-600">
            HireWise AI helps recruitment teams screen hundreds of PDF and DOCX resumes with
            Google Gemini, semantic matching, LangGraph multi-agent workflows, and explainable
            fairness checks—while keeping every hiring decision firmly in human hands.
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <Link to="/register" className="hw-btn-primary px-5 py-3">
              Start Screening <ArrowRight className="h-4 w-4" />
            </Link>
            <Link to="/login" className="hw-btn-secondary px-5 py-3">
              Open Recruiter Demo
            </Link>
          </div>
          <div className="mt-8 grid grid-cols-3 gap-4 border-t border-slate-200 pt-6 text-left">
            <div>
              <div className="text-xl font-semibold text-navy-900">6 Agents</div>
              <div className="text-xs text-slate-500">LangGraph pipeline</div>
            </div>
            <div>
              <div className="text-xl font-semibold text-navy-900">100%</div>
              <div className="text-xs text-slate-500">Human-owned decisions</div>
            </div>
            <div>
              <div className="text-xl font-semibold text-navy-900">PDF + CSV</div>
              <div className="text-xs text-slate-500">Audit-ready reports</div>
            </div>
          </div>
        </div>

        <div className="lg:col-span-7">
          <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-elevated">
            <img
              src={heroVisual}
              alt="HireWise AI candidate alignment and structured screening interface preview"
              className="w-full h-auto object-cover"
            />
          </div>
        </div>
      </div>
    </section>

    {/* Features */}
    <section id="features" className="bg-white border-y border-slate-200 py-16 lg:py-20">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="max-w-2xl">
          <h2 className="text-2xl font-semibold tracking-tight text-navy-900 sm:text-3xl">
            End-to-end intelligence built for real hiring teams
          </h2>
          <p className="mt-2 text-sm text-slate-600">
            Designed to remove manual screening bottlenecks without black-box scoring or automatic rejections.
          </p>
        </div>
        <div className="mt-10 grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
          {FEATURES.map(({ icon: Icon, title, desc }) => (
            <div key={title} className="rounded-xl border border-slate-200 bg-slatebg/50 p-6 transition hover:bg-white hover:shadow-card">
              <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-navy-900 text-white">
                <Icon className="h-5 w-5" />
              </div>
              <h3 className="mt-4 text-base font-semibold text-navy-900">{title}</h3>
              <p className="mt-2 text-sm leading-relaxed text-slate-600">{desc}</p>
            </div>
          ))}
        </div>
      </div>
    </section>

    {/* How It Works */}
    <section id="how-it-works" className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8 lg:py-20">
      <h2 className="text-2xl font-semibold tracking-tight text-navy-900 sm:text-3xl">How HireWise AI Works</h2>
      <div className="mt-10 grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
        {STEPS.map((step) => (
          <div key={step.num} className="hw-card p-6">
            <span className="text-xs font-bold tracking-widest text-navy-600">{step.num}</span>
            <h3 className="mt-2 text-base font-semibold text-navy-900">{step.title}</h3>
            <p className="mt-2 text-sm text-slate-600">{step.desc}</p>
          </div>
        ))}
      </div>
    </section>

    {/* Responsible AI */}
    <section id="responsible-ai" className="bg-navy-900 text-white py-16">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 grid grid-cols-1 gap-8 lg:grid-cols-2 items-center">
        <div>
          <h2 className="text-2xl font-semibold tracking-tight sm:text-3xl">
            AI assists recruiters. Humans make the decision.
          </h2>
          <p className="mt-3 text-sm leading-relaxed text-slate-300">
            Unknown resume fields are never treated as automatic failures. HireWise AI excludes sensitive
            attributes from scoring, flags claims requiring verification, and maintains full audit history
            for recruiter corrections.
          </p>
        </div>
        <div className="space-y-3">
          {[
            'No automatic candidate rejections — every shortlist is human-controlled.',
            'Gender, caste, religion, race, age, and disability excluded from scoring.',
            'Configurable illustrative scoring weights: 40% skills, 25% exp, 15% edu, 10% preferred, 10% projects.',
            'Honest disclosures: automated checks cannot guarantee zero bias.',
          ].map((item) => (
            <div key={item} className="flex items-start gap-3 rounded-lg bg-white/5 border border-white/10 px-4 py-3 text-sm text-slate-100">
              <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-400" />
              <span>{item}</span>
            </div>
          ))}
        </div>
      </div>
    </section>

    {/* Footer */}
    <footer className="bg-white border-t border-slate-200 py-8">
      <div className="mx-auto flex max-w-7xl flex-col items-center justify-between gap-4 px-4 sm:flex-row sm:px-6 lg:px-8">
        <BrandLogo />
        <p className="text-xs text-slate-500">
          HireWise AI — Intelligent Candidate Screening and Recruitment Automation System
        </p>
      </div>
    </footer>
  </div>
);
