import React, { useEffect, useState } from "react";
import { X, Clock, MapPin, Tag, User, Wrench, CheckCircle2, Image as ImageIcon } from "lucide-react";
import { apiRequest } from "../api";
import { OverdueBadge, PriorityBadge, StatusBadge } from "./Badges";

export default function TicketDetailModal({ ticketId, userRole, onClose, onUpdated }) {
  const [detail, setDetail] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [closing, setClosing] = useState(false);

  useEffect(() => {
    let active = true;
    async function load() {
      setLoading(true);
      setError("");
      try {
        const res = await apiRequest(`/tickets/${ticketId}`);
        if (active) setDetail(res);
      } catch (err) {
        if (active) setError(err.message);
      } finally {
        if (active) setLoading(false);
      }
    }
    if (ticketId) load();
    return () => {
      active = false;
    };
  }, [ticketId]);

  async function handleCloseTicket() {
    setClosing(true);
    try {
      await apiRequest(`/tickets/${ticketId}/status`, {
        method: "PATCH",
        body: JSON.stringify({ status: "Closed", note: "Resolution verified and closed via portal." }),
      });
      if (onUpdated) onUpdated();
      onClose();
    } catch (err) {
      setError(err.message);
    } finally {
      setClosing(false);
    }
  }

  return (
    <div className="fixed inset-0 z-50 bg-slate-900/50 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl shadow-2xl max-w-3xl w-full max-h-[90vh] flex flex-col overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-200 flex items-center justify-between bg-slate-50">
          <div className="flex items-center gap-3 flex-wrap">
            <span className="font-mono text-sm font-bold text-blue-700 bg-blue-50 px-2.5 py-1 rounded-md border border-blue-200">
              {ticketId}
            </span>
            {detail && (
              <>
                <StatusBadge status={detail.status} />
                <PriorityBadge priority={detail.priority} />
                <OverdueBadge isOverdue={detail.is_overdue} />
              </>
            )}
          </div>
          <button
            type="button"
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-500 hover:bg-slate-200 transition"
            aria-label="Close modal"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="p-6 overflow-y-auto space-y-6">
          {loading && <div className="text-sm text-slate-500 py-8 text-center">Loading ticket details...</div>}
          {error && <div className="p-3 rounded-lg bg-red-50 text-red-700 text-sm border border-red-200">{error}</div>}

          {detail && (
            <>
              <div>
                <h3 className="text-lg font-bold text-slate-900 mb-2">{detail.title}</h3>
                <p className="text-sm text-slate-700 bg-slate-50 p-3.5 rounded-xl border border-slate-200 leading-relaxed">
                  {detail.description}
                </p>
              </div>

              <div className="grid sm:grid-cols-2 gap-3 text-sm">
                <div className="flex items-center gap-2 text-slate-700">
                  <MapPin className="w-4 h-4 text-slate-400" />
                  <span className="font-medium">Location:</span> {detail.building_name} — {detail.floor_code} ({detail.floor_name})
                </div>
                <div className="flex items-center gap-2 text-slate-700">
                  <Tag className="w-4 h-4 text-slate-400" />
                  <span className="font-medium">Category:</span> {detail.category_name}
                </div>
                <div className="flex items-center gap-2 text-slate-700">
                  <User className="w-4 h-4 text-slate-400" />
                  <span className="font-medium">Requester:</span> {detail.requester_name}
                </div>
                <div className="flex items-center gap-2 text-slate-700">
                  <Wrench className="w-4 h-4 text-slate-400" />
                  <span className="font-medium">Technician:</span> {detail.technician_name || "Unassigned"}
                </div>
                <div className="flex items-center gap-2 text-slate-700">
                  <Clock className="w-4 h-4 text-slate-400" />
                  <span className="font-medium">Submitted:</span> {detail.created_at}
                </div>
                <div className="flex items-center gap-2 text-slate-700">
                  <Clock className="w-4 h-4 text-slate-400" />
                  <span className="font-medium">SLA Deadline:</span> {detail.sla_due_at} ({detail.sla_target_hours}h)
                </div>
              </div>

              {detail.photo_path && (
                <div>
                  <div className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-slate-500 mb-2">
                    <ImageIcon className="w-3.5 h-3.5" /> Attached Photo Evidence
                  </div>
                  <img
                    src={detail.photo_path}
                    alt="Maintenance issue evidence"
                    className="max-h-64 rounded-xl border border-slate-200 object-contain bg-slate-100"
                  />
                </div>
              )}

              {detail.resolution_notes && (
                <div className="p-4 rounded-xl bg-emerald-50 border border-emerald-200">
                  <div className="flex items-center gap-2 text-sm font-bold text-emerald-900 mb-1">
                    <CheckCircle2 className="w-4 h-4" /> Resolution Summary
                  </div>
                  <p className="text-sm text-emerald-800">{detail.resolution_notes}</p>
                  {detail.resolved_at && (
                    <p className="text-xs text-emerald-700 mt-1">
                      Resolved at: {detail.resolved_at} | SLA Met: {detail.sla_met === 1 ? "Yes" : "Breached"}
                    </p>
                  )}
                </div>
              )}

              <div>
                <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-3">
                  Lifecycle Audit Trail (StatusHistory)
                </h4>
                <div className="space-y-3 border-l-2 border-slate-200 ml-2 pl-4">
                  {(detail.history || []).map((h) => (
                    <div key={h.history_id} className="relative">
                      <span className="w-2.5 h-2.5 rounded-full bg-blue-600 absolute -left-[21px] top-1.5 ring-4 ring-white" />
                      <div className="flex items-center justify-between text-xs text-slate-500">
                        <span className="font-semibold text-slate-800">
                          {h.old_status ? `${h.old_status} → ${h.new_status}` : `Created (${h.new_status})`}
                        </span>
                        <span>{h.changed_at}</span>
                      </div>
                      <p className="text-xs text-slate-600 mt-0.5">{h.note}</p>
                      <p className="text-[11px] text-slate-400">By {h.changed_by_name} ({h.changed_by_role})</p>
                    </div>
                  ))}
                </div>
              </div>
            </>
          )}
        </div>

        <div className="px-6 py-3.5 border-t border-slate-200 bg-slate-50 flex items-center justify-end gap-3">
          {detail && detail.status === "Resolved" && ["Coordinator", "Manager", "Admin"].includes(userRole) && (
            <button
              type="button"
              disabled={closing}
              onClick={handleCloseTicket}
              className="px-4 py-2 bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-semibold rounded-lg transition"
            >
              {closing ? "Closing..." : "Verify & Close Ticket"}
            </button>
          )}
          <button
            type="button"
            onClick={onClose}
            className="px-4 py-2 bg-white border border-slate-300 hover:bg-slate-100 text-slate-700 text-sm font-medium rounded-lg transition"
          >
            Close Window
          </button>
        </div>
      </div>
    </div>
  );
}
