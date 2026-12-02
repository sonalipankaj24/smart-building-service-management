import React, { useEffect, useState } from "react";
import { Wrench, Eye, CheckSquare } from "lucide-react";
import { apiRequest } from "../api";
import { OverdueBadge, PriorityBadge, StatusBadge } from "./Badges";

export default function TechnicianConsole({ user, onOpenTicket }) {
  const [tickets, setTickets] = useState([]);
  const [statusFilter, setStatusFilter] = useState("OPEN_GROUP");
  const [loading, setLoading] = useState(true);
  const [activeModal, setActiveModal] = useState(null);
  const [targetStatus, setTargetStatus] = useState("In Progress");
  const [note, setNote] = useState("");
  const [resolutionNotes, setResolutionNotes] = useState("");
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  async function loadMyTasks() {
    setLoading(true);
    try {
      const res = await apiRequest(`/tickets?status=${statusFilter}&limit=150`);
      setTickets(res.tickets || []);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadMyTasks();
  }, [statusFilter]);

  function openUpdateModal(t) {
    setActiveModal(t);
    setTargetStatus(t.status === "Assigned" ? "In Progress" : "Resolved");
    setNote("");
    setResolutionNotes("");
    setErr("");
  }

  async function handleStatusSubmit(e) {
    e.preventDefault();
    if (!activeModal) return;
    setErr("");
    if (targetStatus === "Resolved" && resolutionNotes.trim().length < 10) {
      setErr("Please enter detailed resolution notes (at least 10 characters).");
      return;
    }
    try {
      const res = await apiRequest(`/tickets/${activeModal.ticket_id}/status`, {
        method: "PATCH",
        body: JSON.stringify({
          status: targetStatus,
          note: note.trim(),
          resolution_notes: targetStatus === "Resolved" ? resolutionNotes.trim() : undefined,
        }),
      });
      setMsg(res.message);
      setActiveModal(null);
      loadMyTasks();
    } catch (error) {
      setErr(error.message);
    }
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-900">Technician Task Console</h2>
          <p className="text-sm text-slate-500">
            Assigned queue for <strong>{user.full_name}</strong> ({user.specialty || "Facilities Specialist"})
          </p>
        </div>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
        >
          <option value="OPEN_GROUP">Active Assigned Tasks</option>
          <option value="ALL">All Assigned History</option>
          <option value="Assigned">Assigned</option>
          <option value="In Progress">In Progress</option>
          <option value="On Hold">On Hold</option>
          <option value="Resolved">Resolved</option>
        </select>
      </div>

      {msg && (
        <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-sm flex justify-between">
          <span>{msg}</span>
          <button type="button" onClick={() => setMsg("")} className="font-bold">×</button>
        </div>
      )}

      <div className="grid md:grid-cols-2 gap-4">
        {loading ? (
          <div className="col-span-2 py-8 text-center text-slate-500 bg-white rounded-2xl border border-slate-200">
            Loading your assigned tasks...
          </div>
        ) : tickets.length === 0 ? (
          <div className="col-span-2 py-8 text-center text-slate-500 bg-white rounded-2xl border border-slate-200">
            No tasks match the selected status filter.
          </div>
        ) : (
          tickets.map((t) => (
            <div key={t.ticket_id} className="bg-white rounded-2xl border border-slate-200 shadow-sm p-5 flex flex-col justify-between space-y-4">
              <div>
                <div className="flex items-center justify-between gap-2 mb-2 flex-wrap">
                  <span className="font-mono text-xs font-bold text-blue-700 bg-blue-50 px-2 py-0.5 rounded border border-blue-200">
                    {t.ticket_id}
                  </span>
                  <div className="flex items-center gap-1.5">
                    <PriorityBadge priority={t.priority} />
                    <StatusBadge status={t.status} />
                    <OverdueBadge isOverdue={t.is_overdue} />
                  </div>
                </div>
                <h3 className="font-bold text-slate-900 text-base">{t.title}</h3>
                <p className="text-xs text-slate-500 mt-1">
                  {t.building_name} • {t.floor_code} ({t.floor_name}) • {t.category_name}
                </p>
                <p className="text-sm text-slate-700 mt-2.5 line-clamp-2">{t.description}</p>
              </div>

              <div className="pt-3 border-t border-slate-100 flex items-center justify-between gap-2 flex-wrap">
                <span className="text-xs text-slate-500">SLA Due: {t.sla_due_at}</span>
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => onOpenTicket(t.ticket_id)}
                    className="inline-flex items-center gap-1 px-3 py-1.5 text-xs font-semibold bg-slate-100 text-slate-700 hover:bg-slate-200 rounded-lg"
                  >
                    <Eye className="w-3.5 h-3.5" /> Details
                  </button>
                  {!["Resolved", "Closed"].includes(t.status) && (
                    <button
                      type="button"
                      onClick={() => openUpdateModal(t)}
                      className="inline-flex items-center gap-1 px-3 py-1.5 text-xs font-semibold bg-blue-600 text-white hover:bg-blue-700 rounded-lg"
                    >
                      <Wrench className="w-3.5 h-3.5" /> Update Status
                    </button>
                  )}
                </div>
              </div>
            </div>
          ))
        )}
      </div>

      {activeModal && (
        <div className="fixed inset-0 z-50 bg-slate-900/50 backdrop-blur-sm flex items-center justify-center p-4">
          <form onSubmit={handleStatusSubmit} className="bg-white rounded-2xl shadow-2xl max-w-md w-full p-6 space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="font-bold text-slate-900 flex items-center gap-2">
                <CheckSquare className="w-4 h-4 text-blue-600" />
                Update Task <span className="font-mono text-blue-700">{activeModal.ticket_id}</span>
              </h3>
              <button type="button" onClick={() => setActiveModal(null)} className="text-slate-400 hover:text-slate-700 text-lg font-bold">
                ×
              </button>
            </div>

            {err && <div className="p-2.5 rounded-lg bg-red-50 border border-red-200 text-red-700 text-xs">{err}</div>}

            <div>
              <label className="block text-xs font-semibold uppercase text-slate-600 mb-1">New Work Status</label>
              <select
                value={targetStatus}
                onChange={(e) => setTargetStatus(e.target.value)}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
              >
                <option value="Assigned">Assigned</option>
                <option value="In Progress">In Progress</option>
                <option value="On Hold">On Hold (Parts / Access Delay)</option>
                <option value="Resolved">Resolved (Complete)</option>
              </select>
            </div>

            {targetStatus === "Resolved" ? (
              <div>
                <label className="block text-xs font-semibold uppercase text-slate-600 mb-1">
                  Resolution Notes * (Min 10 characters)
                </label>
                <textarea
                  rows={3}
                  required
                  value={resolutionNotes}
                  onChange={(e) => setResolutionNotes(e.target.value)}
                  placeholder="Describe the repair performed, replaced component, and verification..."
                  className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                />
              </div>
            ) : (
              <div>
                <label className="block text-xs font-semibold uppercase text-slate-600 mb-1">Work Progress Note</label>
                <input
                  type="text"
                  value={note}
                  onChange={(e) => setNote(e.target.value)}
                  placeholder="e.g., Inspecting AHU unit or awaiting spare valve..."
                  className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                />
              </div>
            )}

            <div className="flex justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setActiveModal(null)}
                className="px-4 py-2 text-sm font-medium text-slate-700 bg-slate-100 rounded-lg"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="px-4 py-2 text-sm font-semibold text-white bg-blue-600 hover:bg-blue-700 rounded-lg"
              >
                Save Update
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
