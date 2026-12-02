import React from "react";
import { AlertTriangle } from "lucide-react";

const PRIORITY_STYLES = {
  Critical: "bg-rose-100 text-rose-800 border-rose-200",
  High: "bg-orange-100 text-orange-800 border-orange-200",
  Medium: "bg-amber-100 text-amber-800 border-amber-200",
  Low: "bg-slate-100 text-slate-700 border-slate-200",
};

const STATUS_STYLES = {
  Open: "bg-sky-100 text-sky-800 border-sky-200",
  Assigned: "bg-indigo-100 text-indigo-800 border-indigo-200",
  "In Progress": "bg-violet-100 text-violet-800 border-violet-200",
  "On Hold": "bg-amber-100 text-amber-800 border-amber-200",
  Resolved: "bg-emerald-100 text-emerald-800 border-emerald-200",
  Closed: "bg-slate-200 text-slate-800 border-slate-300",
};

export function PriorityBadge({ priority }) {
  const cls = PRIORITY_STYLES[priority] || "bg-slate-100 text-slate-700";
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold border ${cls}`}>
      {priority}
    </span>
  );
}

export function StatusBadge({ status }) {
  const cls = STATUS_STYLES[status] || "bg-slate-100 text-slate-700";
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold border ${cls}`}>
      {status}
    </span>
  );
}

export function OverdueBadge({ isOverdue }) {
  if (!isOverdue) return null;
  return (
    <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-bold bg-red-600 text-white">
      <AlertTriangle className="w-3 h-3" />
      OVERDUE
    </span>
  );
}
