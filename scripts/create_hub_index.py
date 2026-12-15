
hub_path = r'C:\Users\Monish\Downloads\codex_platform\generated_websites\index.html'

html = '''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Codex — Generated Websites & Web Apps Hub</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <style>
    body { font-family: 'Inter', system-ui, -apple-system, sans-serif; background-color: #0B0E14; color: #F1F5F9; }
    .glass-card {
      background: rgba(255, 255, 255, 0.03);
      backdrop-filter: blur(16px);
      border: 1px solid rgba(255, 255, 255, 0.08);
      transition: all 0.25s cubic-bezier(0.16, 1, 0.3, 1);
    }
    .glass-card:hover {
      background: rgba(255, 255, 255, 0.06);
      border-color: rgba(147, 51, 234, 0.4);
      transform: translateY(-3px);
      box-shadow: 0 20px 40px -15px rgba(0, 0, 0, 0.8);
    }
  </style>
</head>
<body class="min-h-screen p-8 selection:bg-purple-500/30 selection:text-white">
  <div class="max-w-7xl mx-auto space-y-10">

    <!-- Header -->
    <header class="flex flex-col md:flex-row md:items-end justify-between border-b border-white/10 pb-6 gap-4">
      <div>
        <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-purple-500/10 border border-purple-500/20 text-purple-400 text-xs font-semibold uppercase tracking-wider mb-3">
          <span>Codex Autonomous Platform</span>
          <span class="w-1 h-1 rounded-full bg-purple-400"></span>
          <span>Generated Webpages Hub</span>
        </div>
        <h1 class="text-3xl md:text-4xl font-extrabold tracking-tight text-white">Generated Websites & Applications</h1>
        <p class="text-sm text-slate-400 mt-1">All 12 standalone HTML applications and cinematic landing pages synthesized by Codex.</p>
      </div>
      <div class="text-xs text-slate-400 font-mono bg-white/5 border border-white/10 px-4 py-2 rounded-xl">
        Location: <span class="text-purple-300">/generated_websites/</span>
      </div>
    </header>

    <!-- Flagship Landing Pages Section -->
    <section class="space-y-4">
      <div class="flex items-center gap-2">
        <span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
        <h2 class="text-lg font-bold text-white tracking-wide uppercase text-xs">Flagship Cinematic Landing Pages</h2>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">

        <!-- Aura Card -->
        <a href="01_aura_landing_page.html" target="_blank" class="glass-card rounded-2xl p-6 group block relative overflow-hidden">
          <div class="absolute -right-10 -bottom-10 w-44 h-44 bg-blue-600/15 rounded-full blur-3xl pointer-events-none group-hover:bg-blue-600/25 transition-all"></div>
          <div class="flex items-start justify-between mb-4">
            <span class="px-2.5 py-1 rounded-lg text-xs font-semibold bg-blue-500/15 border border-blue-500/30 text-blue-400">Daily Habit OS</span>
            <span class="text-xs font-mono text-slate-400">331 KB • Standalone</span>
          </div>
          <h3 class="text-xl font-bold text-white group-hover:text-blue-400 transition-colors">Aura Landing Page</h3>
          <p class="text-xs text-slate-300 mt-2 leading-relaxed">
            Dark obsidian canvas, liquid-glass cards, 8-second animated gradient headlines, macOS window telemetry, and responsive pricing grid.
          </p>
          <div class="mt-6 flex items-center justify-between text-xs text-blue-400 font-semibold">
            <span>Open Aura Landing Page ➔</span>
            <span class="text-slate-500 font-mono">01_aura_landing_page.html</span>
          </div>
        </a>

        <!-- USD Halo Card -->
        <a href="02_usd_halo_landing_page.html" target="_blank" class="glass-card rounded-2xl p-6 group block relative overflow-hidden">
          <div class="absolute -right-10 -bottom-10 w-44 h-44 bg-amber-600/15 rounded-full blur-3xl pointer-events-none group-hover:bg-amber-600/25 transition-all"></div>
          <div class="flex items-start justify-between mb-4">
            <span class="px-2.5 py-1 rounded-lg text-xs font-semibold bg-amber-500/15 border border-amber-500/30 text-amber-400">Fintech Stablecoin</span>
            <span class="text-xs font-mono text-slate-400">176 KB • Standalone</span>
          </div>
          <h3 class="text-xl font-bold text-white group-hover:text-amber-400 transition-colors">USD Halo Landing Page</h3>
          <p class="text-xs text-slate-300 mt-2 leading-relaxed">
            Warm alabaster canvas (#F5F5F5), midnight plum high-contrast cards (#2B2644), continuous 60fps partner marquees, and pill geometry.
          </p>
          <div class="mt-6 flex items-center justify-between text-xs text-amber-400 font-semibold">
            <span>Open USD Halo Landing Page ➔</span>
            <span class="text-slate-500 font-mono">02_usd_halo_landing_page.html</span>
          </div>
        </a>

      </div>
    </section>

    <!-- Standalone Web Applications Section -->
    <section class="space-y-4 pt-4">
      <div class="flex items-center gap-2">
        <span class="w-2 h-2 rounded-full bg-purple-400"></span>
        <h2 class="text-lg font-bold text-white tracking-wide uppercase text-xs">Standalone Interactive Applications (10 Benchmark Archetypes)</h2>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">

        <!-- App 3: Daily Habit Tracker -->
        <a href="03_daily_habit_tracker_app.html" target="_blank" class="glass-card rounded-xl p-5 group block">
          <span class="px-2 py-0.5 rounded text-[11px] font-semibold bg-emerald-500/15 border border-emerald-500/30 text-emerald-400">Productivity</span>
          <h4 class="text-base font-bold text-white mt-2 group-hover:text-emerald-400 transition-colors">Daily Habit Tracker App</h4>
          <p class="text-xs text-slate-400 mt-1 line-clamp-2">Streak momentum engine, completion percentages, daily check-ins, and ritual loops.</p>
          <div class="mt-4 text-xs text-emerald-400 font-medium flex items-center justify-between">
            <span>Launch App ➔</span>
            <span class="text-slate-500 font-mono text-[10px]">03_daily_habit_tracker_app.html</span>
          </div>
        </a>

        <!-- App 4: Freelance Invoice Tracker -->
        <a href="04_freelance_invoice_tracker_app.html" target="_blank" class="glass-card rounded-xl p-5 group block">
          <span class="px-2 py-0.5 rounded text-[11px] font-semibold bg-amber-500/15 border border-amber-500/30 text-amber-400">Fintech</span>
          <h4 class="text-base font-bold text-white mt-2 group-hover:text-amber-400 transition-colors">Freelance Invoice Tracker App</h4>
          <p class="text-xs text-slate-400 mt-1 line-clamp-2">Client retainers, net-payment terms, line-item tax calculations, and status badges.</p>
          <div class="mt-4 text-xs text-amber-400 font-medium flex items-center justify-between">
            <span>Launch App ➔</span>
            <span class="text-slate-500 font-mono text-[10px]">04_freelance_invoice_tracker_app.html</span>
          </div>
        </a>

        <!-- App 5: Clinic Appointment OS -->
        <a href="05_clinic_appointment_os.html" target="_blank" class="glass-card rounded-xl p-5 group block">
          <span class="px-2 py-0.5 rounded text-[11px] font-semibold bg-cyan-500/15 border border-cyan-500/30 text-cyan-400">Healthcare</span>
          <h4 class="text-base font-bold text-white mt-2 group-hover:text-cyan-400 transition-colors">Clinic Appointment OS</h4>
          <p class="text-xs text-slate-400 mt-1 line-clamp-2">Doctor rosters, patient triage queues, appointment booking, and room allocation.</p>
          <div class="mt-4 text-xs text-cyan-400 font-medium flex items-center justify-between">
            <span>Launch App ➔</span>
            <span class="text-slate-500 font-mono text-[10px]">05_clinic_appointment_os.html</span>
          </div>
        </a>

        <!-- App 6: Restaurant Inventory -->
        <a href="06_restaurant_inventory_app.html" target="_blank" class="glass-card rounded-xl p-5 group block">
          <span class="px-2 py-0.5 rounded text-[11px] font-semibold bg-orange-500/15 border border-orange-500/30 text-orange-400">Logistics</span>
          <h4 class="text-base font-bold text-white mt-2 group-hover:text-orange-400 transition-colors">Restaurant Kitchen Inventory</h4>
          <p class="text-xs text-slate-400 mt-1 line-clamp-2">PAR level reorder thresholds, cold-vault telemetry, and supplier batch logs.</p>
          <div class="mt-4 text-xs text-orange-400 font-medium flex items-center justify-between">
            <span>Launch App ➔</span>
            <span class="text-slate-500 font-mono text-[10px]">06_restaurant_inventory_app.html</span>
          </div>
        </a>

        <!-- App 7: Sports Court Booking -->
        <a href="07_sports_court_booking_app.html" target="_blank" class="glass-card rounded-xl p-5 group block">
          <span class="px-2 py-0.5 rounded text-[11px] font-semibold bg-lime-500/15 border border-lime-500/30 text-lime-400">Sports</span>
          <h4 class="text-base font-bold text-white mt-2 group-hover:text-lime-400 transition-colors">Sports Court Booking App</h4>
          <p class="text-xs text-slate-400 mt-1 line-clamp-2">Tennis, padel & squash courts, floodlight schedules, member reservation slots.</p>
          <div class="mt-4 text-xs text-lime-400 font-medium flex items-center justify-between">
            <span>Launch App ➔</span>
            <span class="text-slate-500 font-mono text-[10px]">07_sports_court_booking_app.html</span>
          </div>
        </a>

        <!-- App 8: Sales CRM Pipeline -->
        <a href="08_sales_crm_pipeline_app.html" target="_blank" class="glass-card rounded-xl p-5 group block">
          <span class="px-2 py-0.5 rounded text-[11px] font-semibold bg-blue-500/15 border border-blue-500/30 text-blue-400">Sales CRM</span>
          <h4 class="text-base font-bold text-white mt-2 group-hover:text-blue-400 transition-colors">Sales CRM Pipeline</h4>
          <p class="text-xs text-slate-400 mt-1 line-clamp-2">MEDDIC deal stages, pipeline value forecasting, account activity, and lead status.</p>
          <div class="mt-4 text-xs text-blue-400 font-medium flex items-center justify-between">
            <span>Launch App ➔</span>
            <span class="text-slate-500 font-mono text-[10px]">08_sales_crm_pipeline_app.html</span>
          </div>
        </a>

        <!-- App 9: Security Event Log -->
        <a href="09_security_event_log_app.html" target="_blank" class="glass-card rounded-xl p-5 group block">
          <span class="px-2 py-0.5 rounded text-[11px] font-semibold bg-rose-500/15 border border-rose-500/30 text-rose-400">Cybersecurity</span>
          <h4 class="text-base font-bold text-white mt-2 group-hover:text-rose-400 transition-colors">Security Event Log Viewer</h4>
          <p class="text-xs text-slate-400 mt-1 line-clamp-2">SOC threat monitoring, brute-force IP bans, audit trails, and security alerts.</p>
          <div class="mt-4 text-xs text-rose-400 font-medium flex items-center justify-between">
            <span>Launch App ➔</span>
            <span class="text-slate-500 font-mono text-[10px]">09_security_event_log_app.html</span>
          </div>
        </a>

        <!-- App 10: Hackathon Team Finder -->
        <a href="10_hackathon_team_finder_app.html" target="_blank" class="glass-card rounded-xl p-5 group block">
          <span class="px-2 py-0.5 rounded text-[11px] font-semibold bg-purple-500/15 border border-purple-500/30 text-purple-400">Collaboration</span>
          <h4 class="text-base font-bold text-white mt-2 group-hover:text-purple-400 transition-colors">Hackathon Team Finder</h4>
          <p class="text-xs text-slate-400 mt-1 line-clamp-2">Skill matrix tags, project pitches, join requests, and team roster formation.</p>
          <div class="mt-4 text-xs text-purple-400 font-medium flex items-center justify-between">
            <span>Launch App ➔</span>
            <span class="text-slate-500 font-mono text-[10px]">10_hackathon_team_finder_app.html</span>
          </div>
        </a>

        <!-- App 11: Personal Expense Tracker -->
        <a href="11_personal_expense_tracker_app.html" target="_blank" class="glass-card rounded-xl p-5 group block">
          <span class="px-2 py-0.5 rounded text-[11px] font-semibold bg-teal-500/15 border border-teal-500/30 text-teal-400">Finance</span>
          <h4 class="text-base font-bold text-white mt-2 group-hover:text-teal-400 transition-colors">Personal Expense Tracker</h4>
          <p class="text-xs text-slate-400 mt-1 line-clamp-2">Spending categories, liquidity burn rate, recurring subscriptions, and net cashflow.</p>
          <div class="mt-4 text-xs text-teal-400 font-medium flex items-center justify-between">
            <span>Launch App ➔</span>
            <span class="text-slate-500 font-mono text-[10px]">11_personal_expense_tracker_app.html</span>
          </div>
        </a>

        <!-- App 12: Calendar Reminder App -->
        <a href="12_calendar_reminder_app.html" target="_blank" class="glass-card rounded-xl p-5 group block">
          <span class="px-2 py-0.5 rounded text-[11px] font-semibold bg-indigo-500/15 border border-indigo-500/30 text-indigo-400">Productivity</span>
          <h4 class="text-base font-bold text-white mt-2 group-hover:text-indigo-400 transition-colors">Calendar & Task Reminders</h4>
          <p class="text-xs text-slate-400 mt-1 line-clamp-2">Circadian deep-work blocks, schedule planner, time blocking, and task alerts.</p>
          <div class="mt-4 text-xs text-indigo-400 font-medium flex items-center justify-between">
            <span>Launch App ➔</span>
            <span class="text-slate-500 font-mono text-[10px]">12_calendar_reminder_app.html</span>
          </div>
        </a>

      </div>
    </section>

  </div>
</body>
</html>
'''

with open(hub_path, 'w', encoding='utf-8') as f:
    f.write(html)

print('Generated websites hub index created at:', hub_path)
