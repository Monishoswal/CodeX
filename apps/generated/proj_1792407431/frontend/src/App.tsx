import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { LayoutDashboard, Settings, ShieldAlert, Play, Save, RefreshCw, ChevronRight, CheckCircle2 } from 'lucide-react';

// --- Types ---
type Page = 'dashboard' | 'fixtures';

interface QuarantineRecord {
  id: string;
  source: string;
  error: string;
  timestamp: string;
}

// --- Mock Data ---
const INITIAL_QUARANTINE: QuarantineRecord[] = [
  { id: 'REC-992', source: 'Stripe_API', error: 'Schema Mismatch: Missing TaxID', timestamp: '2023-10-27 10:00' },
  { id: 'REC-995', source: 'Salesforce_Sync', error: 'Invalid Currency Code', timestamp: '2023-10-27 11:30' },
];

export default function App() {
  const [activePage, setActivePage] = useState<Page>('dashboard');
  const [quarantine, setQuarantine] = useState(INITIAL_QUARANTINE);

  const handleOverride = (id: string) => {
    setQuarantine(prev => prev.filter(r => r.id !== id));
  };

  return (
    <div className="min-h-screen bg-[#F8FAFC] text-[#0F172A] font-sans flex flex-col">
      {/* Header */}
      <header className="bg-[#0F172A] text-white p-4 flex items-center justify-between border-b border-[#334155]">
        <div className="flex items-center gap-2">
          <ShieldAlert className="text-[#2563EB]" />
          <h1 className="font-bold text-lg tracking-tight">AuditFlow Sales Engine</h1>
        </div>
        <nav className="flex gap-1">
          {(['dashboard', 'fixtures'] as Page[]).map((p) => (
            <button
              key={p}
              onClick={() => setActivePage(p)}
              className={`px-4 py-2 rounded-sm text-sm font-medium transition-all ${activePage === p ? 'bg-[#2563EB] text-white' : 'hover:bg-[#334155]'}`}
            >
              {p.charAt(0).toUpperCase() + p.slice(1)}
            </button>
          ))}
        </nav>
      </header>

      {/* Main Content */}
      <main className="flex-1 p-6">
        <AnimatePresence mode="wait">
          {activePage === 'dashboard' ? (
            <DashboardView key="dashboard" quarantine={quarantine} onOverride={handleOverride} />
          ) : (
            <FixturesView key="fixtures" />
          )}
        </AnimatePresence>
      </main>
    </div>
  );
}

function DashboardView({ quarantine, onOverride }: { quarantine: QuarantineRecord[], onOverride: (id: string) => void }) {
  return (
    <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -10 }} className="space-y-6">
      <div className="grid grid-cols-3 gap-4">
        {['Pipeline Health', 'Active Runs', 'Quarantine Count'].map((title, i) => (
          <div key={i} className="bg-white p-6 rounded-sm border border-[#E2E8F0] shadow-sm">
            <p className="text-xs text-[#334155] uppercase font-bold">{title}</p>
            <p className="text-3xl font-bold mt-2">{i === 2 ? quarantine.length : '98.2%'}</p>
          </div>
        ))}
      </div>

      <div className="bg-white p-6 rounded-sm border border-[#E2E8F0]">
        <h2 className="font-bold mb-4 flex items-center gap-2"><ShieldAlert size={18} /> Quarantine Review</h2>
        <table className="w-full text-sm">
          <thead className="text-left text-[#334155] border-b">
            <tr><th className="pb-2">ID</th><th className="pb-2">Source</th><th className="pb-2">Error</th><th className="pb-2">Action</th></tr>
          </thead>
          <tbody>
            {quarantine.map(r => (
              <tr key={r.id} className="border-b last:border-0">
                <td className="py-3 font-mono">{r.id}</td>
                <td className="py-3">{r.source}</td>
                <td className="py-3 text-[#DC2626]">{r.error}</td>
                <td className="py-3">
                  <button onClick={() => onOverride(r.id)} className="bg-[#16A34A] text-white px-3 py-1 rounded-sm text-xs hover:opacity-90">Override</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </motion.div>
  );
}

function FixturesView() {
  return (
    <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -10 }} className="grid grid-cols-2 gap-6">
      <div className="bg-white p-6 rounded-sm border border-[#E2E8F0]">
        <h2 className="font-bold mb-4 flex items-center gap-2"><Settings size={18} /> Fixture Editor</h2>
        <textarea className="w-full h-64 p-4 bg-[#F1F5F9] rounded-sm font-mono text-xs border border-[#CBD5E1]" defaultValue="const validate = (record) => { return record.amount > 0; };" />
        <button className="mt-4 flex items-center gap-2 bg-[#0F172A] text-white px-4 py-2 rounded-sm text-sm"><Save size={16} /> Save Version</button>
      </div>
      <div className="bg-white p-6 rounded-sm border border-[#E2E8F0]">
        <h2 className="font-bold mb-4 flex items-center gap-2"><Play size={18} /> Test Runner</h2>
        <div className="space-y-3">
          {['Normalize Data', 'Run Validation', 'Quarantine Check', 'Aggregate'].map((step, i) => (
            <div key={i} className="flex items-center gap-3 p-3 border rounded-sm bg-[#F8FAFC]">
              <div className="w-6 h-6 rounded-full bg-[#E2E8F0] flex items-center justify-center text-[10px]">{i + 1}</div>
              <span className="text-sm font-medium">{step}</span>
              <ChevronRight className="ml-auto text-[#94A3B8]" size={16} />
            </div>
          ))}
          <button className="w-full mt-4 flex items-center justify-center gap-2 bg-[#2563EB] text-white py-3 rounded-sm font-bold">
            <RefreshCw size={16} /> Execute Monthly Closing
          </button>
        </div>
      </div>
    </motion.div>
  );
}