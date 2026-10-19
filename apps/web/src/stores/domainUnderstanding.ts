import { ProductUnderstanding, UnderstandingItem, ClarificationQuestion } from '../types';

export function deriveCanonicalUnderstanding(prompt: string, projectName?: string): ProductUnderstanding {
  const p = (prompt || projectName || 'Custom Workflow Pipeline').toLowerCase();
  const name = projectName || 'Custom Software Pipeline';

  let goal = `Build and deploy an automated pipeline for ${name}.`;
  let summary = `Deconstructed workflow specification for ${name}, validating schema integrity and orchestrating reports.`;
  let targetUsers = ['Data Operations', 'System Administrators', 'Product Analysts'];
  let inputTitle = 'Source Record Dataset';
  let inputDesc = 'Structured event or record payload provided via batch ingest or API stream.';
  let outputTitle = 'Verified Dataset & Analytics Report';
  let outputDesc = 'Cleansed records, domain metrics summary, and status overview dashboard.';
  let rule1Title = 'Primary Field Validation';
  let rule1Desc = 'Validate that critical identifiers and dates are non-null and correctly formatted.';
  let rule2Title = 'Numerical Range & Integrity Check';
  let rule2Desc = 'Ensure numerical quantities and metrics meet non-negative threshold boundaries.';

  if (p.includes('calendar') || p.includes('schedule') || p.includes('reminder') || p.includes('agenda')) {
    goal = 'Schedule, track, and alert on upcoming events, deadlines, and time commitments.';
    summary = 'Deconstructs agenda items, validates event timestamps, resolves double-booking conflicts, and dispatches reminders.';
    targetUsers = ['Executives', 'Project Managers', 'Team Leads'];
    inputTitle = 'Calendar Events & Reminders Feed';
    inputDesc = 'Structured JSON/CSV feed of event titles, start times, end times, and attendee lists.';
    outputTitle = 'Conflict-Free Schedule & Notification Queue';
    outputDesc = 'Chronological schedule matrix, conflict warnings, and dispatchable notification payload.';
    rule1Title = 'Timestamp Chronology Validation';
    rule1Desc = 'Ensure start_time precedes end_time and all timestamps conform to ISO-8601 UTC.';
    rule2Title = 'Overlap & Conflict Detection';
    rule2Desc = 'Flag and isolate overlapping reservations for identical attendees or resource rooms.';
  } else if (p.includes('habit') || p.includes('streak') || p.includes('routine')) {
    goal = 'Log daily habit check-ins, verify completion consistency, and compute streak milestones.';
    summary = 'Validates daily check-in logs, isolates missed days, computes unbroken streak scores, and produces monthly consistency analytics.';
    targetUsers = ['Personal Development Enthusiasts', 'Coaches', 'Accountability Partners'];
    inputTitle = 'Habit Check-In Ledger';
    inputDesc = 'Daily check-in logs containing habit_id, checkin_date, completion_status, and streak_points.';
    outputTitle = 'Streak Consistency Dashboard & Milestone Alerts';
    outputDesc = 'Aggregated monthly streak totals, current unbroken streak records, and milestone achievement notifications.';
    rule1Title = 'Daily Check-In Uniqueness';
    rule1Desc = 'Prevent duplicate check-ins for the same habit within a single 24-hour calendar window.';
    rule2Title = 'Streak Point Integrity';
    rule2Desc = 'Validate that streak points are non-negative integers incrementing only on verified completions.';
  } else if (p.includes('fitness') || p.includes('workout') || p.includes('exercise')) {
    goal = 'Track workout sessions, validate performance metrics, and aggregate volume trends.';
    summary = 'Ingests training logs, verifies exercise type and sets/reps consistency, and visualizes monthly volume progression.';
    targetUsers = ['Athletes', 'Trainers', 'Fitness Enthusiasts'];
    inputTitle = 'Workout Session Logs';
    inputDesc = 'Log entries with workout_date, exercise_name, sets, reps, weight_kg, and perceived exertion.';
    outputTitle = 'Training Volume & Progressive Overload Analytics';
    outputDesc = 'Summary of total volume lifted, personal records detected, and weekly recovery indices.';
    rule1Title = 'Set and Rep Realism Bounds';
    rule1Desc = 'Verify sets > 0 and reps > 0; flag anomalous weight or duration values for manual review.';
    rule2Title = 'Rest Interval Validation';
    rule2Desc = 'Calculate elapsed rest intervals between consecutive sets to detect recording discrepancies.';
  } else if (p.includes('expense') || p.includes('budget') || p.includes('receipt') || p.includes('finance')) {
    goal = 'Validate financial transactions, categorize expenditures, and generate monthly budget reports.';
    summary = 'Scans expense receipts, enforces policy spending limits, groups transactions by category, and alerts on variance.';
    targetUsers = ['Finance Teams', 'Accounting Managers', 'Department Budget Holders'];
    inputTitle = 'Expense Receipt Batch';
    inputDesc = 'Financial ledger records with transaction_id, date, vendor, category, and total_amount.';
    outputTitle = 'Monthly Expense Breakdown & Policy Variance Report';
    outputDesc = 'Category totals, spending velocity charts, and flagged transactions exceeding corporate policy.';
    rule1Title = 'Mandatory Receipt & Vendor Identification';
    rule1Desc = 'Require valid receipt_id, vendor name, and positive currency amounts on every ledger row.';
    rule2Title = 'Policy Approval Thresholds';
    rule2Desc = 'Automatically route expenses exceeding $500 to department supervisor approval queues.';
  } else if (p.includes('order') || p.includes('ecommerce') || p.includes('cart') || p.includes('fulfillment')) {
    goal = 'Ingest customer orders, reconcile fulfillment statuses, and calculate revenue metrics.';
    summary = 'Validates customer order streams, filters cancelled items, aggregates revenue by product line, and generates reconciliation reports.';
    targetUsers = ['E-Commerce Operators', 'Fulfillment Managers', 'Revenue Accountants'];
    inputTitle = 'Customer Order Feed';
    inputDesc = 'Order records including order_id, customer_id, order_date, line_items, and subtotal_amount.';
    outputTitle = 'Order Reconciliation & Revenue Breakdown';
    outputDesc = 'Delivered order counts, fulfilled revenue totals, refund rates, and fulfillment bottleneck alerts.';
    rule1Title = 'Order Line Item Consistency';
    rule1Desc = 'Ensure item_count > 0, unit_price > 0, and calculated subtotal matches line items sum.';
    rule2Title = 'Status Transition Validation';
    rule2Desc = 'Enforce valid fulfillment state machine (created -> processing -> shipped -> delivered).';
  } else if (p.includes('shift') || p.includes('attendance') || p.includes('timesheet') || p.includes('payroll')) {
    goal = 'Audit employee shift logs, compute billable hours, and calculate overtime totals.';
    summary = 'Validates clock-in/out timestamps, checks break compliance, aggregates regular and overtime hours, and prepares payroll reports.';
    targetUsers = ['HR Managers', 'Operations Supervisors', 'Payroll Specialists'];
    inputTitle = 'Shift Timesheet Records';
    inputDesc = 'Employee timestamp logs containing employee_id, clock_in, clock_out, and department_code.';
    outputTitle = 'Payroll Hours Summary & Overtime Breakdown';
    outputDesc = 'Total regular hours, overtime multipliers, break duration audits, and labor cost summaries.';
    rule1Title = 'Timestamp Ordering & Maximum Shift Limit';
    rule1Desc = 'Enforce clock_in < clock_out and flag any single continuous shift exceeding 14 hours.';
    rule2Title = 'Mandatory Meal Break Compliance';
    rule2Desc = 'Verify that shifts exceeding 6 hours record a compliant rest break of at least 30 minutes.';
  } else if (p.includes('inventory') || p.includes('warehouse') || p.includes('stock')) {
    goal = 'Monitor warehouse inventory levels, trigger low-stock alerts, and value current holdings.';
    summary = 'Ingests SKU stock logs, validates quantity counts, checks minimum threshold reorder points, and outputs inventory valuation reports.';
    targetUsers = ['Warehouse Managers', 'Supply Chain Planners', 'Procurement Officers'];
    inputTitle = 'SKU Inventory Stock Ledger';
    inputDesc = 'Warehouse stock reports with sku_id, warehouse_bin, quantity_on_hand, and unit_cost.';
    outputTitle = 'Inventory Valuation & Reorder Notification Report';
    outputDesc = 'Stock level matrix, total asset valuation by category, and automated reorder purchase requisitions.';
    rule1Title = 'Non-Negative Inventory Constraint';
    rule1Desc = 'Ensure quantity_on_hand is a non-negative integer; flag negative discrepancies immediately.';
    rule2Title = 'Safety Stock Threshold Trigger';
    rule2Desc = 'Generate procurement requisitions whenever available stock falls below safety_buffer_level.';
  } else if (p.includes('security') || p.includes('threat') || p.includes('siem') || p.includes('incident')) {
    goal = 'Triage security event logs, correlate suspicious vectors, and isolate high-severity threats.';
    summary = 'Streams audit events, filters benign noise, calculates threat risk scores, and routes high-priority alerts to SOC engineers.';
    targetUsers = ['Security Operations Engineers', 'Threat Analysts', 'Compliance Officers'];
    inputTitle = 'Security Audit Event Stream';
    inputDesc = 'Structured event log containing event_id, timestamp, source_ip, principal_id, and action_type.';
    outputTitle = 'Threat Incident Report & SOC Alert Dispatch';
    outputDesc = 'Incident severity distribution, correlated attack vectors, and automated quarantine action logs.';
    rule1Title = 'Audit Event Immutability';
    rule1Desc = 'Verify digital signature and hash integrity of incoming security event entries.';
    rule2Title = 'Severity Triage Escalation';
    rule2Desc = 'Trigger P1 escalation workflow for any event with severity_score >= 85 or root privilege changes.';
  } else if (p.includes('booking') || p.includes('court') || p.includes('reservation')) {
    goal = 'Manage facility reservations, enforce scheduling rules, and prevent double bookings.';
    summary = 'Ingests reservation requests, validates facility operating hours, verifies membership eligibility, and issues booking confirmations.';
    targetUsers = ['Facility Managers', 'Members', 'Front Desk Staff'];
    inputTitle = 'Facility Booking Requests';
    inputDesc = 'Reservation requests containing reservation_id, facility_id, user_id, start_time, and duration_minutes.';
    outputTitle = 'Daily Court & Facility Utilization Schedule';
    outputDesc = 'Confirmed bookings ledger, peak utilization heatmaps, and automated guest confirmation notices.';
    rule1Title = 'Double-Booking Prevention';
    rule1Desc = 'Assert that no two overlapping reservations can be booked for the same facility asset.';
    rule2Title = 'Operating Hours Enforcement';
    rule2Desc = 'Ensure booking time windows fall strictly within active operating hours (06:00 - 22:00).';
  } else if (p.includes('csv') || p.includes('sales') || p.includes('monthly totals')) {
    goal = 'Ingest monthly transaction CSVs, validate records, compute monthly aggregates, and build an executive report.';
    summary = 'Validates incoming CSV rows, checks for missing required columns, computes month-by-month financial aggregates, and visualizes performance trends.';
    targetUsers = ['Operations Analysts', 'Finance Officers', 'General Managers'];
    inputTitle = 'Monthly CSV Transaction Batch';
    inputDesc = 'Delimited file containing date, amount, category, and transaction metadata.';
    outputTitle = 'Executive Monthly Summary Dashboard';
    outputDesc = 'Total sales volume, average transaction size, category performance, and anomaly report.';
    rule1Title = 'Required Header & Column Validation';
    rule1Desc = 'Verify presence of date and amount columns with strict header schema validation.';
    rule2Title = 'Numeric Amount Coercion';
    rule2Desc = 'Enforce numeric conversion on amount fields, dropping or routing non-numeric entries to quarantine.';
  }

  const inputs: UnderstandingItem[] = [
    {
      id: 'inp-1',
      title: inputTitle,
      description: inputDesc,
      attribution: 'user_stated',
      editable: false,
    },
    {
      id: 'inp-2',
      title: 'Historical Reference & Calibration Set',
      description: `Baseline domain reference data used to validate schema constraints and calibrate thresholds for ${name}.`,
      attribution: 'assumption',
      editable: true,
    },
    {
      id: 'inp-3',
      title: 'Environment Configuration Tokens',
      description: 'API credentials, storage directory paths, and webhook callback targets.',
      attribution: 'ai_recommendation',
      editable: true,
    },
  ];

  const outputs: UnderstandingItem[] = [
    {
      id: 'out-1',
      title: outputTitle,
      description: outputDesc,
      attribution: 'user_stated',
      editable: false,
    },
    {
      id: 'out-2',
      title: 'Structured Validation Audit Trail',
      description: 'JSON log detailing verified row counts, quarantined malformed records, and execution timestamps.',
      attribution: 'ai_recommendation',
      editable: true,
    },
    {
      id: 'out-3',
      title: 'Rejection & Anomaly Manifest',
      description: 'Isolated collection of records failing validation rules, with specific failure reasons and remediation hints.',
      attribution: 'assumption',
      editable: true,
    },
  ];

  const business_rules: UnderstandingItem[] = [
    {
      id: 'rule-1',
      title: rule1Title,
      description: rule1Desc,
      attribution: 'user_stated',
      editable: false,
    },
    {
      id: 'rule-2',
      title: rule2Title,
      description: rule2Desc,
      attribution: 'user_stated',
      editable: false,
    },
    {
      id: 'rule-3',
      title: 'Deterministic Failure Isolation',
      description: 'Malformed entries must not abort pipeline execution; invalid records are safely quarantined with descriptive errors.',
      attribution: 'ai_recommendation',
      editable: true,
    },
    {
      id: 'rule-4',
      title: 'Strict Output Schema Adherence',
      description: 'All downstream reports and database records must conform to the typed Pydantic/TypeScript contract.',
      attribution: 'assumption',
      editable: true,
    },
  ];

  const assumptions: UnderstandingItem[] = [
    {
      id: 'asm-1',
      title: 'UTF-8 Character Encoding Standard',
      description: 'All ingested datasets and strings are encoded using UTF-8 standard charset.',
      attribution: 'assumption',
      editable: true,
    },
    {
      id: 'asm-2',
      title: 'Idempotent Pipeline Execution',
      description: 'Re-running the workflow on identical input data produces deterministic, bit-for-bit identical output.',
      attribution: 'assumption',
      editable: true,
    },
    {
      id: 'asm-3',
      title: 'Zero Silent Data Dropping',
      description: 'Every input record is accounted for: either processed successfully or recorded in the rejection manifest.',
      attribution: 'ai_recommendation',
      editable: true,
    },
  ];

  const clarifications: ClarificationQuestion[] = [
    {
      id: 'cq-error-handling',
      question: `How should malformed records in ${name} be handled?`,
      context: 'When an incoming record fails validation or has missing required fields.',
      options: ['Quarantine to rejection log and continue', 'Fail fast and halt entire batch', 'Coerce defaults and flag warning'],
      default_choice: 'Quarantine to rejection log and continue',
      selected_choice: 'Quarantine to rejection log and continue',
    },
    {
      id: 'cq-reporting-cadence',
      question: `What reporting frequency does ${name} require?`,
      context: 'Configures aggregation windows and automated delivery intervals.',
      options: ['Real-time streaming dashboard', 'Daily summary digests', 'Monthly rollup totals'],
      default_choice: 'Real-time streaming dashboard',
      selected_choice: 'Real-time streaming dashboard',
    },
    {
      id: 'cq-storage-retention',
      question: 'What is the required data retention policy for output records?',
      context: 'Determines database indexing and historical archiving frequency.',
      options: ['30 days active cache', '1 year rolling retention', 'Indefinite audit archive'],
      default_choice: '1 year rolling retention',
      selected_choice: '1 year rolling retention',
    },
  ];

  return {
    goal,
    summary,
    target_users: targetUsers,
    inputs,
    outputs,
    business_rules,
    assumptions,
    clarifications,
  };
}
