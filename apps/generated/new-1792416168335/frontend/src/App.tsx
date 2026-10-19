import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { LayoutDashboard, ShieldCheck, CheckCircle2, TrendingUp, Users, Activity } from 'lucide-react';

// --- Types ---
type Page = 'dashboard' | 'admin';

interface Habit {
  id: string;
  name: string;
  streak: number;
  completed: boolean;
}

// --- Components ---
const Header = ({ activePage, setPage }: { activePage: Page; setPage: (p: Page) => void }) => (
  <nav className="bg-slate-900 border-b border-slate-800 p-4 flex justify-between items-center sticky top-0 z-50">
    <div className="flex items-center gap-2 text-indigo-500 font-bold text-xl">
      <Activity /> HabitFlow
    </div>
    <div className="flex gap-2">
      {[
        { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
        { id: 'admin', label: 'Admin Panel', icon: ShieldCheck },
      ].map((item) => (
        <button
          key={item.id}
          onClick={() => setPage(item.id as Page)}
          className={`flex items-center gap-2 px-4 py-2 rounded-xl transition-all ${
            activePage === item.id ? 'bg-indigo-600 text-white' : 'text-slate-400 hover:bg-slate-800'
          }`}
        >
          <item.icon size={18} /> {item.label}
        </button>
      ))}
    </div>
  </nav>
);

const Dashboard = () => {
  const [habits, setHabits] = useState<Habit[]>([
    { id: '1', name: 'Morning Meditation', streak: 12, completed: false },
    { id: '2', name: 'Code Review', streak: 5, completed: true },
  ]);

  const handleCheckIn = (id: string) => {
    setHabits(prev => prev.map(h => h.id === id ? { ...h, completed: !h.completed, streak: h.completed ? h.streak - 1 : h.streak + 1 } : h));
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <div className="lg:col-span-2 bg-slate-800 p-6 rounded-xl border border-slate-700">
        <h2 className="text-lg font-semibold mb-4 flex items-center gap-2"><TrendingUp /> Weekly Trends</h2>
        <div className="h-48 flex items-end gap-2">
          {[40, 60, 45, 80, 70, 90, 85].map((h, i) => (
            <motion.div key={i} initial={{ height: 0 }} animate={{ height: `${h}%` }} className="flex-1 bg-indigo-500 rounded-t-lg" />
          ))}
        </div>
      </div>
      <div className="bg-slate-800 p-6 rounded-xl border border-slate-700">
        <h2 className="text-lg font-semibold mb-4">Today's Habits</h2>
        <div className="space-y-3">
          {habits.map(h => (
            <div key={h.id} className="flex justify-between items-center p-3 bg-slate-900 rounded-xl">
              <span>{h.name} <span className="text-indigo-400 text-sm">({h.streak} days)</span></span>
              <button onClick={() => handleCheckIn(h.id)} className={`p-2 rounded-full ${h.completed ? 'text-green-500' : 'text-slate-600'}`}>
                <CheckCircle2 />
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

const AdminPanel = () => (
  <div className="bg-slate-800 p-6 rounded-xl border border-slate-700">
    <h2 className="text-lg font-semibold mb-6 flex items-center gap-2"><Users /> User Management</h2>
    <table className="w-full text-left">
      <thead><tr className="text-slate-400 border-b border-slate-700"><th>User</th><th>Role</th><th>Status</th></tr></thead>
      <tbody>
        <tr className="border-b border-slate-700">
          <td className="py-4">Alex Rivera</td>
          <td>Admin</td>
          <td><span className="text-green-400">Active</span></td>
        </tr>
      </tbody>
    </table>
  </div>
);

// --- Main App ---
export default function App() {
  const [activePage, setActivePage] = useState<Page>('dashboard');

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 font-sans">
      <Header activePage={activePage} setPage={setActivePage} />
      <main className="p-8 max-w-6xl mx-auto">
        <AnimatePresence mode="wait">
          <motion.div
            key={activePage}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            transition={{ duration: 0.2 }}
          >
            {activePage === 'dashboard' ? <Dashboard /> : <AdminPanel />}
          </motion.div>
        </AnimatePresence>
      </main>
    </div>
  );
}