import React, { useState, useMemo, useCallback } from 'react';

const INITIAL_DATA = [
  { id: 1, title: 'Morning Meditation', category: 'Wellness', status: 'completed', streak: 12, goal: '15 mins' },
  { id: 2, title: 'Read Technical Docs', category: 'Learning', status: 'pending', streak: 5, goal: '30 mins' },
  { id: 3, title: 'Hydration Goal', category: 'Health', status: 'partial', streak: 0, goal: '8 glasses' },
  { id: 4, title: 'Code Review', category: 'Work', status: 'completed', streak: 22, goal: '1 hour' },
  { id: 5, title: 'Evening Stretch', category: 'Fitness', status: 'pending', streak: 0, goal: '10 mins' },
];

export default function App() {
  const [habits, setHabits] = useState(INITIAL_DATA);
  const [search, setSearch] = useState('');
  const [filter, setFilter] = useState('all');
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [darkMode, setDarkMode] = useState(false);
  const [toast, setToast] = useState('');

  const triggerToast = (msg: string) => {
    setToast(msg);
    setTimeout(() => setToast(''), 3000);
  };

  const filteredHabits = useMemo(() => {
    return habits.filter(h => 
      (filter === 'all' || h.status === filter) &&
      h.title.toLowerCase().includes(search.toLowerCase())
    );
  }, [habits, search, filter]);

  const stats = useMemo(() => ({
    total: habits.length,
    completed: habits.filter(h => h.status === 'completed').length,
    avgStreak: Math.round(habits.reduce((acc, h) => acc + h.streak, 0) / habits.length)
  }), [habits]);

  const toggleStatus = (id: number) => {
    setHabits(prev => prev.map(h => h.id === id ? { ...h, status: h.status === 'completed' ? 'pending' : 'completed' } : h));
    triggerToast('Habit status updated');
  };

  return (
    <div className={`min-h-screen font-sans ${darkMode ? 'bg-slate-900 text-white' : 'bg-slate-50 text-slate-900'}`}>
      {/* Header */}
      <header className="sticky top-0 z-10 bg-white/80 backdrop-blur-md border-b border-slate-200 px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 bg-[#0F3D5E] rounded-lg flex items-center justify-center text-white font-bold">LF</div>
          <h1 className="text-xl font-bold tracking-tight">LedgerFlow <span className="text-[#0B6E66]">Monthly Totals</span></h1>
        </div>
        <div className="flex items-center gap-4">
          <input 
            type="text" 
            placeholder="Search habits..." 
            className="px-4 py-2 rounded-full bg-slate-100 border border-slate-200 text-sm focus:outline-none focus:ring-2 focus:ring-[#0B6E66]"
            onChange={(e) => setSearch(e.target.value)}
          />
          <button onClick={() => setDarkMode(!darkMode)} className="p-2 rounded-full hover:bg-slate-100">🌙</button>
          <button onClick={() => setIsModalOpen(true)} className="bg-[#0F3D5E] text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-[#0B6E66] transition-all">New Habit</button>
        </div>
      </header>

      <main className="p-6 max-w-6xl mx-auto">
        {/* Stats */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          {[
            { label: 'Total Habits', value: stats.total },
            { label: 'Completed Today', value: stats.completed },
            { label: 'Avg Streak', value: `${stats.avgStreak} Days` }
          ].map((stat, i) => (
            <div key={i} className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm">
              <p className="text-slate-500 text-sm">{stat.label}</p>
              <p className="text-3xl font-bold mt-1 text-[#0F3D5E]">{stat.value}</p>
            </div>
          ))}
        </div>

        {/* Filters */}
        <div className="flex gap-2 mb-6">
          {['all', 'completed', 'pending', 'partial'].map(f => (
            <button 
              key={f} 
              onClick={() => setFilter(f)}
              className={`px-4 py-1.5 rounded-full text-sm capitalize ${filter === f ? 'bg-[#0B6E66] text-white' : 'bg-slate-200'}`}
            >{f}</button>
          ))}
        </div>

        {/* Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {filteredHabits.map(habit => (
            <div key={habit.id} className="bg-white p-5 rounded-xl border border-slate-200 hover:shadow-md transition-all group">
              <div className="flex justify-between items-start mb-4">
                <span className="text-xs font-bold uppercase tracking-wider text-[#0B6E66] bg-[#0B6E66]/10 px-2 py-1 rounded">{habit.category}</span>
                <button onClick={() => toggleStatus(habit.id)} className={`w-6 h-6 rounded-full border-2 ${habit.status === 'completed' ? 'bg-[#0B6E66] border-[#0B6E66]' : 'border-slate-300'}`} />
              </div>
              <h3 className="font-bold text-lg">{habit.title}</h3>
              <p className="text-slate-500 text-sm mt-1">Goal: {habit.goal}</p>
              <div className="mt-4 flex items-center justify-between">
                <span className="text-sm font-medium">🔥 {habit.streak} Day Streak</span>
                <button className="text-xs text-red-500 hover:underline" onClick={() => setHabits(habits.filter(h => h.id !== habit.id))}>Delete</button>
              </div>
            </div>
          ))}
        </div>
      </main>

      {/* Toast */}
      {toast && <div className="fixed bottom-6 right-6 bg-slate-900 text-white px-6 py-3 rounded-lg shadow-xl animate-bounce">{toast}</div>}

      {/* Modal */}
      {isModalOpen && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50">
          <div className="bg-white p-8 rounded-2xl w-full max-w-md">
            <h2 className="text-xl font-bold mb-4">Create New Habit</h2>
            <input className="w-full p-3 border rounded-lg mb-4" placeholder="Habit Title" />
            <div className="flex justify-end gap-3">
              <button onClick={() => setIsModalOpen(false)} className="px-4 py-2 text-slate-500">Cancel</button>
              <button onClick={() => { setIsModalOpen(false); triggerToast('Habit Created'); }} className="bg-[#0F3D5E] text-white px-4 py-2 rounded-lg">Save</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}