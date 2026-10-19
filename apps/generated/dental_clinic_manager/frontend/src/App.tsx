import React, { useState, useMemo, useEffect } from 'react';

type Appointment = {
  id: string;
  patient_name: string;
  email: string;
  phone: string;
  start_time: string;
  duration_minutes: number;
  status: 'Scheduled' | 'Completed' | 'Cancelled';
  amount: number;
  payment_status: 'Paid' | 'Pending';
};

const INITIAL_DATA: Appointment[] = [
  { id: '1', patient_name: 'Alice Freeman', email: 'alice@example.com', phone: '555-0101', start_time: '09:00 AM', duration_minutes: 45, status: 'Completed', amount: 150, payment_status: 'Paid' },
  { id: '2', patient_name: 'Robert Chen', email: 'robert@example.com', phone: '555-0102', start_time: '10:30 AM', duration_minutes: 30, status: 'Scheduled', amount: 200, payment_status: 'Pending' },
  { id: '3', patient_name: 'Sarah Jenkins', email: 'sarah@example.com', phone: '555-0103', start_time: '01:00 PM', duration_minutes: 60, status: 'Scheduled', amount: 350, payment_status: 'Pending' },
  { id: '4', patient_name: 'Marcus Thorne', email: 'marcus@example.com', phone: '555-0104', start_time: '02:30 PM', duration_minutes: 45, status: 'Cancelled', amount: 0, payment_status: 'Pending' },
  { id: '5', patient_name: 'Elena Rodriguez', email: 'elena@example.com', phone: '555-0105', start_time: '04:00 PM', duration_minutes: 30, status: 'Completed', amount: 120, payment_status: 'Paid' },
];

export default function App() {
  const [appointments, setAppointments] = useState<Appointment[]>(INITIAL_DATA);
  const [search, setSearch] = useState('');
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [toast, setToast] = useState<string | null>(null);

  const stats = useMemo(() => ({
    total: appointments.length,
    revenue: appointments.filter(a => a.payment_status === 'Paid').reduce((acc, curr) => acc + curr.amount, 0),
    active: appointments.filter(a => a.status === 'Scheduled').length
  }), [appointments]);

  const filtered = useMemo(() => 
    appointments.filter(a => a.patient_name.toLowerCase().includes(search.toLowerCase())),
    [appointments, search]
  );

  const showToast = (msg: string) => {
    setToast(msg);
    setTimeout(() => setToast(null), 3000);
  };

  const handleAdd = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const formData = new FormData(e.currentTarget);
    const newAppt: Appointment = {
      id: Date.now().toString(),
      patient_name: formData.get('name') as string,
      email: formData.get('email') as string,
      phone: formData.get('phone') as string,
      start_time: '09:00 AM',
      duration_minutes: 30,
      status: 'Scheduled',
      amount: 100,
      payment_status: 'Pending'
    };
    setAppointments([...appointments, newAppt]);
    setIsModalOpen(false);
    showToast('New appointment created successfully');
  };

  return (
    <div className="min-h-screen bg-[#F9FBFC] text-[#102A43] font-sans">
      <nav className="sticky top-0 z-10 bg-white border-b border-slate-200 px-8 py-4 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 bg-[#86198F] rounded-lg flex items-center justify-center text-white font-bold">DF</div>
          <h1 className="text-xl font-bold tracking-tight">DentistFlow</h1>
        </div>
        <div className="flex items-center gap-4">
          <input 
            type="text" 
            placeholder="Search patients..." 
            className="px-4 py-2 bg-slate-100 rounded-lg outline-none focus:ring-2 ring-[#86198F]"
            onChange={(e) => setSearch(e.target.value)}
          />
          <button onClick={() => setIsModalOpen(true)} className="bg-[#86198F] text-white px-5 py-2 rounded-lg hover:bg-[#701477] transition-all active:scale-95">
            + New Appointment
          </button>
        </div>
      </nav>

      <main className="p-8 max-w-7xl mx-auto">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          {[
            { label: 'Total Appointments', val: stats.total },
            { label: 'Active Sessions', val: stats.active },
            { label: 'Total Revenue', val: `$${stats.revenue}` }
          ].map((s, i) => (
            <div key={i} className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm">
              <p className="text-sm text-slate-500">{s.label}</p>
              <h2 className="text-3xl font-bold mt-1 text-[#86198F]">{s.val}</h2>
            </div>
          ))}
        </div>

        <div className="bg-white rounded-2xl border border-slate-200 overflow-hidden">
          <table className="w-full text-left">
            <thead className="bg-slate-50 border-b border-slate-200">
              <tr>
                <th className="p-4">Patient</th>
                <th className="p-4">Time</th>
                <th className="p-4">Status</th>
                <th className="p-4">Billing</th>
                <th className="p-4">Actions</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map(a => (
                <tr key={a.id} className="border-b border-slate-100 hover:bg-slate-50 transition-colors">
                  <td className="p-4 font-medium">{a.patient_name}</td>
                  <td className="p-4 text-slate-600">{a.start_time}</td>
                  <td className="p-4">
                    <span className={`px-2 py-1 rounded-full text-xs font-semibold ${a.status === 'Completed' ? 'bg-green-100 text-[#0B7266]' : 'bg-amber-100 text-amber-800'}`}>
                      {a.status}
                    </span>
                  </td>
                  <td className="p-4">${a.amount} ({a.payment_status})</td>
                  <td className="p-4">
                    <button onClick={() => setAppointments(appointments.filter(x => x.id !== a.id))} className="text-red-500 hover:underline text-sm">Delete</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </main>

      {isModalOpen && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <form onSubmit={handleAdd} className="bg-white p-8 rounded-2xl w-full max-w-md shadow-2xl">
            <h2 className="text-2xl font-bold mb-6">New Appointment</h2>
            <input name="name" required placeholder="Patient Name" className="w-full p-3 mb-4 border rounded-lg" />
            <input name="email" required type="email" placeholder="Email" className="w-full p-3 mb-4 border rounded-lg" />
            <input name="phone" required placeholder="Phone" className="w-full p-3 mb-6 border rounded-lg" />
            <div className="flex gap-4">
              <button type="button" onClick={() => setIsModalOpen(false)} className="flex-1 py-3 border rounded-lg">Cancel</button>
              <button type="submit" className="flex-1 py-3 bg-[#86198F] text-white rounded-lg">Save</button>
            </div>
          </form>
        </div>
      )}

      {toast && (
        <div className="fixed bottom-8 right-8 bg-[#0B7266] text-white px-6 py-3 rounded-lg shadow-lg animate-bounce">
          {toast}
        </div>
      )}
    </div>
  );
}