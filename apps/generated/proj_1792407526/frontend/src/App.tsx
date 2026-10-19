import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { LayoutDashboard, Database, ShieldAlert, GitBranch, CheckCircle, AlertTriangle, History, ChevronRight } from 'lucide-react';

// Types
type Page = 'dashboard' | 'fixtures';

interface AuditLog {
  id: string;
  timestamp: string;
  event: string;
  status: 'success' | 'danger';
}

// Mock Data
const INITIAL_LOGS: AuditLog[] = [
  { id: '1', timestamp: '10:42:01', event: 'Batch #8829 Ingested', status: 'success' },
  { id: '2', timestamp: '10:40:15', event: 'Fixture v2.1.0 Applied', status: 'success' },
  { id: '3', timestamp: '10:38:44', event: 'Schema Mismatch: Transaction #441', status: 'danger' },
];

export default function App() {
  const [activePage, setActivePage] = useState<Page>('dashboard');

  return (
    <div className="min-h-screen bg-[#F8FAFC] text-[#0F172A] font-sans selection:bg-[#3B82F6] selection:text-white">
      <nav className="border-b border-slate-200 bg-white px-6 py-4 flex items-center justify-between sticky top-0 z-50">
        <div className="flex items-center gap-2">
          <div className="bg-[#0F172A] p-2 rounded-sm"><ShieldAlert className="text-white w-5 h-5" /></div>
          <h1 className="font-semibold text-lg tracking-tight">AuditFlow</h1>
        </div>
        <div className="flex gap-1 bg-slate-100 p-1 rounded-sm">
          {(['dashboard', 'fixtures'] as Page[]).map((p) => (
            <button
              key={p}
              onClick={() => setActivePage(p)}
              className={`px-4 py-1.5 text-sm font-medium rounded-sm transition-all ${activePage === p ? 'bg-white shadow-sm text-[#3B82F6]' : 'text-slate-600 hover:text-[#0F172A]'}`}
            >
              {p === 'dashboard' ? 'Pipeline Health' : 'Fixture Library'}
            </button>
          ))}
        </div>
      </nav>

      <main className="p-6 max-w-7xl mx-auto">
        <AnimatePresence mode="wait">
          {activePage === 'dashboard' ? <DashboardView /> : <FixtureView />}
        </AnimatePresence>
      </main>
    </div>
  );
}

function DashboardView() {
  return (
    <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -10 }} className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white p-6 rounded-sm border border-slate-200 shadow-sm">
          <h3 className="text-sm font-semibold text-slate-500 mb-2">Success Rate</h3>
          <p className="text-3xl font-bold text-[#10B981]">98.4%</p>
        </div>
        <div className="bg-white p-6 rounded-sm border border-slate-200 shadow-sm">
          <h3 className="text-sm font-semibold text-slate-500 mb-2">Quarantine Queue</h3>
          <p className="text-3xl font-bold text-[#EF4444]">12</p>
        </div>
        <div className="bg-white p-6 rounded-sm border border-slate-200 shadow-sm">
          <h3 className="text-sm font-semibold text-slate-500 mb-2">Active Pipeline</h3>
          <p className="text-sm font-medium text-[#3B82F6] mt-2">Validation In Progress</p>
        </div>
      </div>

      <div className="bg-white rounded-sm border border-slate-200 shadow-sm p-6">
        <h2 className="text-lg font-semibold mb-4 flex items-center gap-2"><History className="w-5 h-5" /> Recent Audit Logs</h2>
        <div className="space-y-3">
          {INITIAL_LOGS.map(log => (
            <div key={log.id} className="flex items-center justify-between p-3 bg-slate-50 rounded-sm border border-slate-100">
              <span className="text-sm font-mono">{log.timestamp}</span>
              <span className="text-sm font-medium">{log.event}</span>
              <span className={`px-2 py-0.5 text-[10px] uppercase font-bold rounded-sm ${log.status === 'success' ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}`}>
                {log.status}
              </span>
            </div>
          ))}
        </div>
      </div>
    </motion.div>
  );
}

function FixtureView() {
  const [version, setVersion] = useState('v2.1.0');
  
  return (
    <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -10 }} className="grid grid-cols-3 gap-6">
      <div className="col-span-1 bg-white p-6 rounded-sm border border-slate-200 shadow-sm space-y-4">
        <h2 className="font-semibold">Version Selector</h2>
        <select value={version} onChange={(e) => setVersion(e.target.value)} className="w-full p-2 border border-slate-200 rounded-sm">
          <option>v2.1.0 (Current)</option>
          <option>v2.0.9 (Rollback)</option>
          <option>v1.9.0 (Deprecated)</option>
        </select>
        <div className="pt-4 border-t border-slate-100">
          <p className="text-xs text-slate-500 mb-1">Logic Hash</p>
          <code className="text-[10px] bg-slate-100 p-2 block rounded-sm">0x8f2a...9921</code>
        </div>
      </div>
      
      <div className="col-span-2 bg-white p-6 rounded-sm border border-slate-200 shadow-sm">
        <h2 className="font-semibold mb-4">Diff Viewer: {version}</h2>
        <div className="h-64 bg-slate-900 rounded-sm p-4 text-slate-300 font-mono text-xs overflow-auto">
          <p className="text-green-400">+ {`"tax_calculation": "v2.1.0"`}</p>
          <p className="text-red-400">- {`"tax_calculation": "v2.0.9"`}</p>
          <p>  {`"validation_strictness": "high"`}</p>
        </div>
        <button className="mt-4 bg-[#3B82F6] text-white px-4 py-2 rounded-sm text-sm font-medium hover:bg-blue-700 transition-colors">
          Commit Version Change
        </button>
      </div>
    </motion.div>
  );
}