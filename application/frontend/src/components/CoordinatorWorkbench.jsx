import React, { useEffect, useState } from "react";
import { Search, UserCheck, SlidersHorizontal, Eye, AlertTriangle } from "lucide-react";
import { apiRequest } from "../api";
import { OverdueBadge, PriorityBadge, StatusBadge } from "./Badges";

export default function CoordinatorWorkbench({ meta, onOpenTicket }) {
  const [tickets, setTickets] = useState([]);
  const [total, setTotal] = useState(0);
  const [technicians, setTechnicians] = useState([]);
  const [loading, setLoading] = useState(true);

  // Filters
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("OPEN_GROUP");
  const [priorityFilter, setPriorityFilter] = useState("ALL");
  const [buildingFilter, setBuildingFilter] = useState("ALL");
  const [categoryFilter, setCategoryFilter] = useState("ALL");
  const [overdueOnly, setOverdueOnly] = useState(false);

  // Action modal state
  const [selectedTicket, setSelectedTicket] = useState(null);
  const [assignTechId, setAssignTechId] = useState("");
  const [assignNote, setAssignNote] = useState("");
  const [newPriority, setNewPriority] = useState("Medium");
  const [actionMsg, setActionMsg] = useState("");
  const [actionErr, setActionErr] = useState("");

  async function loadData() {
    setLoading(true);
    try {
      const qs = new URLSearchParams({
        status: statusFilter,
        priority: priorityFilter,
        building_id: buildingFilter,
        category_id: categoryFilter,
        overdue_only: String(overdueOnly),
        limit: "150",
      });
      if (search.trim()) qs.set("search", search.trim());

      const [tRes, techRes] = await Promise.all([
        apiRequest(`/tickets?${qs.toString()}`),
        apiRequest("/technicians"),
      ]);
      setTickets(tRes.tickets || []);
      setTotal(tRes.total || 0);
      setTechnicians(techRes.technicians || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadData();
  }, [statusFilter, priorityFilter, buildingFilter, categoryFilter, overdueOnly]);

  function openTriageModal(ticket) {
    setSelectedTicket(ticket);
    setAssignTechId(ticket.assigned_technician_id || technicians[0]?.technician_id || "");
    setAssignNote("");
    setNewPriority(ticket.priority);
    setActionErr("");
  }

  async function handleAssign() {
    if (!selectedTicket || !assignTechId) return;
    setActionErr("");
    try {
      const res = await apiRequest(`/tickets/${selectedTicket.ticket_id}/assign`, {
        method: "PATCH",
        body: JSON.stringify({ technician_id: assignTechId, note: assignNote }),
      });
      setActionMsg(res.message);
      setSelectedTicket(null);
      loadData();
    } catch (err) {
      setActionErr(err.message);
    }
  }

  async function handlePriorityUpdate() {
    if (!selectedTicket) return;
    setActionErr("");
    try {
      const res = await apiRequest(`/tickets/${selectedTicket.ticket_id}/priority`, {
        method: "PATCH",
        body: JSON.stringify({ priority: newPriority, note: assignNote }),
      });
      setActionMsg(`${selectedTicket.ticket_id}: ${res.message}`);
      setSelectedTicket(null);
      loadData();
    } catch (err) {
      setActionErr(err.message);
    }
  }

  const unassignedCount = tickets.filter((t) => !t.assigned_technician_id).length;
  const overdueCount = tickets.filter((t) => t.is_overdue).length;

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-900">Facilities Coordinator Workbench</h2>
          <p className="text-sm text-slate-500">Triage incoming requests, balance technician workload, and resolve overdue alerts.</p>
        </div>
        <div className="flex items-center gap-3 text-xs">
          <div className="px-3 py-2 rounded-xl bg-white border border-slate-200 shadow-sm">
            Matching Tickets: <strong className="text-slate-900">{total}</strong>
          </div>
          <div className="px-3 py-2 rounded-xl bg-amber-50 border border-amber-200 text-amber-800">
            Unassigned Shown: <strong>{unassignedCount}</strong>
          </div>
          <div className="px-3 py-2 rounded-xl bg-red-50 border border-red-200 text-red-800">
            Overdue Shown: <strong>{overdueCount}</strong>
          </div>
        </div>
      </div>

      {actionMsg && (
        <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-sm flex justify-between">
          <span>{actionMsg}</span>
          <button type="button" onClick={() => setActionMsg("")} className="font-bold">×</button>
        </div>
      )}

      {/* Technician Active Workload Strip */}
      <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-sm">
        <div className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-2.5">
          Live Technician Active Workload
        </div>
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2.5">
          {technicians.map((tech) => (
            <div key={tech.technician_id} className="p-2.5 rounded-xl bg-slate-50 border border-slate-200">
              <div className="text-xs font-bold text-slate-900 truncate">{tech.full_name}</div>
              <div className="text-[11px] text-slate-500 truncate">{tech.specialty}</div>
              <div className="mt-1.5 flex items-center justify-between text-xs">
                <span className="text-slate-600">Active:</span>
                <span className={`font-bold ${tech.active_ticket_count > 8 ? "text-red-600" : "text-blue-700"}`}>
                  {tech.active_ticket_count}
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Filter Bar */}
      <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-sm space-y-3">
        <div className="flex flex-wrap gap-3 items-center">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              loadData();
            }}
            className="flex-1 min-w-[220px] flex gap-2"
          >
            <div className="relative flex-1">
              <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search Ticket ID, issue, or requester..."
                className="w-full pl-9 pr-3 py-2 border border-slate-300 rounded-lg text-sm outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <button
              type="submit"
              className="px-4 py-2 bg-slate-900 text-white text-sm font-medium rounded-lg hover:bg-slate-800 transition"
            >
              Search
            </button>
          </form>

          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
          >
            <option value="OPEN_GROUP">All Active (Open Backlog)</option>
            <option value="ALL">All Statuses</option>
            <option value="Open">Open (Unassigned)</option>
            <option value="Assigned">Assigned</option>
            <option value="In Progress">In Progress</option>
            <option value="On Hold">On Hold</option>
            <option value="Resolved">Resolved</option>
            <option value="Closed">Closed</option>
          </select>

          <select
            value={priorityFilter}
            onChange={(e) => setPriorityFilter(e.target.value)}
            className="px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
          >
            <option value="ALL">All Priorities</option>
            <option value="Critical">Critical</option>
            <option value="High">High</option>
            <option value="Medium">Medium</option>
            <option value="Low">Low</option>
          </select>

          <select
            value={buildingFilter}
            onChange={(e) => setBuildingFilter(e.target.value)}
            className="px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
          >
            <option value="ALL">All Buildings</option>
            {(meta?.buildings || []).map((b) => (
              <option key={b.building_id} value={b.building_id}>
                {b.building_name}
              </option>
            ))}
          </select>

          <select
            value={categoryFilter}
            onChange={(e) => setCategoryFilter(e.target.value)}
            className="px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
          >
            <option value="ALL">All Categories</option>
            {(meta?.categories || []).map((c) => (
              <option key={c.category_id} value={c.category_id}>
                {c.category_name}
              </option>
            ))}
          </select>

          <label className="inline-flex items-center gap-2 px-3 py-2 rounded-lg border border-red-200 bg-red-50 text-red-800 text-sm font-medium cursor-pointer">
            <input
              type="checkbox"
              checked={overdueOnly}
              onChange={(e) => setOverdueOnly(e.target.checked)}
              className="rounded text-red-600"
            />
            <AlertTriangle className="w-4 h-4" /> Overdue Only
          </label>
        </div>
      </div>

      {/* Queue Table */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-slate-50 border-b border-slate-200 text-xs font-semibold uppercase text-slate-500">
                <th className="py-3 px-4">Ticket ID</th>
                <th className="py-3 px-4">Issue & Building</th>
                <th className="py-3 px-4">Category</th>
                <th className="py-3 px-4">Priority</th>
                <th className="py-3 px-4">Status / SLA</th>
                <th className="py-3 px-4">Assigned Tech</th>
                <th className="py-3 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-sm">
              {loading ? (
                <tr>
                  <td colSpan={7} className="py-8 text-center text-slate-500">
                    Loading request queue...
                  </td>
                </tr>
              ) : tickets.length === 0 ? (
                <tr>
                  <td colSpan={7} className="py-8 text-center text-slate-500">
                    No maintenance requests match the active filters.
                  </td>
                </tr>
              ) : (
                tickets.map((t) => (
                  <tr key={t.ticket_id} className="hover:bg-slate-50">
                    <td className="py-3 px-4 font-mono text-xs font-bold text-blue-700">{t.ticket_id}</td>
                    <td className="py-3 px-4">
                      <div className="font-medium text-slate-900">{t.title}</div>
                      <div className="text-xs text-slate-500">
                        {t.building_name} • {t.floor_code} • By {t.requester_name}
                      </div>
                    </td>
                    <td className="py-3 px-4 text-slate-700 text-xs">{t.category_name}</td>
                    <td className="py-3 px-4">
                      <PriorityBadge priority={t.priority} />
                    </td>
                    <td className="py-3 px-4">
                      <div className="flex items-center gap-1.5 flex-wrap">
                        <StatusBadge status={t.status} />
                        <OverdueBadge isOverdue={t.is_overdue} />
                      </div>
                      <div className="text-[11px] text-slate-400 mt-0.5">Due: {t.sla_due_at}</div>
                    </td>
                    <td className="py-3 px-4 text-slate-700">
                      {t.technician_name || <span className="text-amber-700 font-semibold">Unassigned</span>}
                    </td>
                    <td className="py-3 px-4 text-right space-x-2 whitespace-nowrap">
                      {!["Resolved", "Closed"].includes(t.status) && (
                        <button
                          type="button"
                          onClick={() => openTriageModal(t)}
                          className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-semibold bg-indigo-50 text-indigo-700 hover:bg-indigo-100 rounded-lg transition"
                        >
                          <UserCheck className="w-3.5 h-3.5" /> Assign / Priority
                        </button>
                      )}
                      <button
                        type="button"
                        onClick={() => onOpenTicket(t.ticket_id)}
                        className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-semibold bg-slate-100 text-slate-700 hover:bg-slate-200 rounded-lg transition"
                      >
                        <Eye className="w-3.5 h-3.5" /> View
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Assign & Priority Modal */}
      {selectedTicket && (
        <div className="fixed inset-0 z-50 bg-slate-900/50 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl shadow-2xl max-w-lg w-full p-6 space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="font-bold text-slate-900 flex items-center gap-2">
                <SlidersHorizontal className="w-4 h-4 text-indigo-600" />
                Triage Ticket <span className="font-mono text-blue-700">{selectedTicket.ticket_id}</span>
              </h3>
              <button
                type="button"
                onClick={() => setSelectedTicket(null)}
                className="text-slate-400 hover:text-slate-700 text-lg font-bold"
              >
                ×
              </button>
            </div>
            <p className="text-xs text-slate-600 bg-slate-50 p-3 rounded-lg border border-slate-200">
              {selectedTicket.title} — {selectedTicket.building_name} ({selectedTicket.floor_code})
            </p>

            {actionErr && (
              <div className="p-2.5 rounded-lg bg-red-50 border border-red-200 text-red-700 text-xs">{actionErr}</div>
            )}

            <div>
              <label className="block text-xs font-semibold uppercase text-slate-600 mb-1">
                Assign Maintenance Technician
              </label>
              <select
                value={assignTechId}
                onChange={(e) => setAssignTechId(e.target.value)}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
              >
                {technicians.map((tech) => (
                  <option key={tech.technician_id} value={tech.technician_id}>
                    {tech.full_name} — {tech.specialty} ({tech.active_ticket_count} active)
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold uppercase text-slate-600 mb-1">
                Calibrate Priority (Recalculates SLA Due)
              </label>
              <select
                value={newPriority}
                onChange={(e) => setNewPriority(e.target.value)}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
              >
                {["Critical", "High", "Medium", "Low"].map((p) => (
                  <option key={p} value={p}>{p}</option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold uppercase text-slate-600 mb-1">
                Coordinator Note (Optional)
              </label>
              <input
                type="text"
                value={assignNote}
                onChange={(e) => setAssignNote(e.target.value)}
                placeholder="Reason for assignment or priority change..."
                className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
              />
            </div>

            <div className="flex flex-wrap justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={handlePriorityUpdate}
                className="px-4 py-2 bg-amber-600 hover:bg-amber-700 text-white text-sm font-semibold rounded-lg transition"
              >
                Update Priority
              </button>
              <button
                type="button"
                onClick={handleAssign}
                className="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold rounded-lg transition"
              >
                Save Technician Assignment
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
