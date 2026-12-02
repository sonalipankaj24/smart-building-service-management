import React, { useEffect, useState } from "react";
import { CheckCircle2, ClipboardList, PlusCircle, Upload, Eye } from "lucide-react";
import { apiRequest } from "../api";
import { OverdueBadge, PriorityBadge, StatusBadge } from "./Badges";

export default function EmployeePortal({ meta, onOpenTicket }) {
  const [tab, setTab] = useState("submit");
  const [tickets, setTickets] = useState([]);
  const [loadingList, setLoadingList] = useState(false);

  // Submission form state
  const [buildingId, setBuildingId] = useState("");
  const [floorId, setFloorId] = useState("");
  const [categoryId, setCategoryId] = useState("");
  const [priority, setPriority] = useState("Medium");
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [photoFile, setPhotoFile] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const [formError, setFormError] = useState("");
  const [createdInfo, setCreatedInfo] = useState(null);

  useEffect(() => {
    if (meta?.buildings?.length && !buildingId) {
      setBuildingId(meta.buildings[0].building_id);
    }
    if (meta?.categories?.length && !categoryId) {
      setCategoryId(meta.categories[0].category_id);
    }
  }, [meta]);

  const availableFloors = (meta?.floors || []).filter((f) => f.building_id === buildingId);

  useEffect(() => {
    if (availableFloors.length > 0) {
      const stillValid = availableFloors.some((f) => String(f.floor_id) === String(floorId));
      if (!stillValid) setFloorId(String(availableFloors[0].floor_id));
    } else {
      setFloorId("");
    }
  }, [buildingId, meta]);

  async function loadMyTickets() {
    setLoadingList(true);
    try {
      const res = await apiRequest("/tickets?limit=100");
      setTickets(res.tickets || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoadingList(false);
    }
  }

  useEffect(() => {
    loadMyTickets();
  }, []);

  async function handleSubmit(e) {
    e.preventDefault();
    setFormError("");
    setCreatedInfo(null);

    if (title.trim().length < 5) {
      setFormError("Issue summary title must be at least 5 characters.");
      return;
    }
    if (description.trim().length < 15) {
      setFormError("Please provide at least 15 characters describing the issue and exact spot.");
      return;
    }

    const fd = new FormData();
    fd.append("building_id", buildingId);
    fd.append("floor_id", floorId);
    fd.append("category_id", categoryId);
    fd.append("priority", priority);
    fd.append("title", title.trim());
    fd.append("description", description.trim());
    if (photoFile) {
      fd.append("photo", photoFile);
    }

    setSubmitting(true);
    try {
      const res = await apiRequest("/tickets", { method: "POST", body: fd });
      setCreatedInfo(res);
      setTitle("");
      setDescription("");
      setPhotoFile(null);
      await loadMyTickets();
    } catch (err) {
      setFormError(err.message);
    } finally {
      setSubmitting(false);
    }
  }

  const slaMap = Object.fromEntries((meta?.sla_rules || []).map((r) => [r.priority, r]));

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-900">Employee Service Portal</h2>
          <p className="text-sm text-slate-500">Report a building maintenance issue or track your submitted requests.</p>
        </div>
        <div className="inline-flex rounded-xl bg-slate-200/70 p-1">
          <button
            type="button"
            onClick={() => setTab("submit")}
            className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-semibold transition ${
              tab === "submit" ? "bg-white text-blue-700 shadow-sm" : "text-slate-600 hover:text-slate-900"
            }`}
          >
            <PlusCircle className="w-4 h-4" /> Submit Request
          </button>
          <button
            type="button"
            onClick={() => {
              setTab("list");
              loadMyTickets();
            }}
            className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-semibold transition ${
              tab === "list" ? "bg-white text-blue-700 shadow-sm" : "text-slate-600 hover:text-slate-900"
            }`}
          >
            <ClipboardList className="w-4 h-4" /> My Requests ({tickets.length})
          </button>
        </div>
      </div>

      {tab === "submit" && (
        <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 max-w-3xl">
          {createdInfo && (
            <div className="mb-6 p-4 rounded-xl bg-emerald-50 border border-emerald-200 flex items-start justify-between gap-4">
              <div className="flex items-start gap-3">
                <CheckCircle2 className="w-5 h-5 text-emerald-600 mt-0.5" />
                <div>
                  <h4 className="font-bold text-emerald-900 text-sm">
                    Request Submitted! Ticket ID:{" "}
                    <span className="font-mono bg-white px-2 py-0.5 rounded border border-emerald-300">
                      {createdInfo.ticket_id}
                    </span>
                  </h4>
                  <p className="text-xs text-emerald-800 mt-1">
                    Status: <strong>{createdInfo.status}</strong> | Target SLA Resolution:{" "}
                    <strong>{createdInfo.sla_due_at}</strong> ({createdInfo.sla_target_hours}h)
                  </p>
                </div>
              </div>
              <button
                type="button"
                onClick={() => onOpenTicket(createdInfo.ticket_id)}
                className="text-xs font-semibold text-emerald-800 underline hover:text-emerald-950"
              >
                View Ticket
              </button>
            </div>
          )}

          {formError && (
            <div className="mb-4 p-3 rounded-lg bg-red-50 border border-red-200 text-red-700 text-sm">
              {formError}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-5">
            <div className="grid sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Building *</label>
                <select
                  value={buildingId}
                  onChange={(e) => setBuildingId(e.target.value)}
                  required
                  className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white focus:ring-2 focus:ring-blue-500 outline-none"
                >
                  {(meta?.buildings || []).map((b) => (
                    <option key={b.building_id} value={b.building_id}>
                      {b.building_name} ({b.location_zone})
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Floor *</label>
                <select
                  value={floorId}
                  onChange={(e) => setFloorId(e.target.value)}
                  required
                  className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white focus:ring-2 focus:ring-blue-500 outline-none"
                >
                  {availableFloors.map((f) => (
                    <option key={f.floor_id} value={f.floor_id}>
                      {f.floor_code} — {f.floor_name}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div className="grid sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Issue Category *</label>
                <select
                  value={categoryId}
                  onChange={(e) => setCategoryId(e.target.value)}
                  required
                  className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white focus:ring-2 focus:ring-blue-500 outline-none"
                >
                  {(meta?.categories || []).map((c) => (
                    <option key={c.category_id} value={c.category_id}>
                      {c.category_name}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Priority Level *</label>
                <select
                  value={priority}
                  onChange={(e) => setPriority(e.target.value)}
                  required
                  className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white focus:ring-2 focus:ring-blue-500 outline-none"
                >
                  {["Critical", "High", "Medium", "Low"].map((p) => (
                    <option key={p} value={p}>
                      {p} (SLA: {slaMap[p]?.resolution_sla_hours || "-"}h)
                    </option>
                  ))}
                </select>
                {slaMap[priority] && (
                  <p className="text-[11px] text-slate-500 mt-1">{slaMap[priority].description}</p>
                )}
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Issue Summary Title *</label>
              <input
                type="text"
                required
                minLength={5}
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="e.g., Conference room AC not cooling on Floor 4"
                className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 outline-none"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">
                Detailed Description * <span className="text-xs text-slate-400">(minimum 15 characters)</span>
              </label>
              <textarea
                rows={4}
                required
                minLength={15}
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Describe exact wing/room, symptoms, and safety urgency..."
                className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 outline-none"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">
                Attach Photo <span className="text-xs text-slate-400">(Optional — JPG, PNG, WEBP up to 5 MB)</span>
              </label>
              <label className="flex items-center gap-3 px-4 py-3 border border-dashed border-slate-300 rounded-xl bg-slate-50 hover:bg-slate-100 cursor-pointer transition">
                <Upload className="w-4 h-4 text-slate-500" />
                <span className="text-sm text-slate-600">
                  {photoFile ? `Selected: ${photoFile.name} (${(photoFile.size / 1024).toFixed(1)} KB)` : "Click to upload image evidence"}
                </span>
                <input
                  type="file"
                  accept=".jpg,.jpeg,.png,.webp"
                  onChange={(e) => setPhotoFile(e.target.files?.[0] || null)}
                  className="hidden"
                />
              </label>
            </div>

            <div className="pt-2">
              <button
                type="submit"
                disabled={submitting}
                className="px-6 py-2.5 bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white font-semibold rounded-lg text-sm transition shadow-sm"
              >
                {submitting ? "Submitting Request..." : "Submit Maintenance Request"}
              </button>
            </div>
          </form>
        </div>
      )}

      {tab === "list" && (
        <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-slate-50 border-b border-slate-200 text-xs font-semibold uppercase text-slate-500">
                  <th className="py-3 px-4">Ticket ID</th>
                  <th className="py-3 px-4">Issue & Location</th>
                  <th className="py-3 px-4">Category</th>
                  <th className="py-3 px-4">Priority</th>
                  <th className="py-3 px-4">Status</th>
                  <th className="py-3 px-4">Technician</th>
                  <th className="py-3 px-4">SLA Due</th>
                  <th className="py-3 px-4 text-right">Details</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-sm">
                {loadingList ? (
                  <tr>
                    <td colSpan={8} className="py-8 text-center text-slate-500">
                      Loading your requests...
                    </td>
                  </tr>
                ) : tickets.length === 0 ? (
                  <tr>
                    <td colSpan={8} className="py-8 text-center text-slate-500">
                      You have not submitted any maintenance requests yet.
                    </td>
                  </tr>
                ) : (
                  tickets.map((t) => (
                    <tr key={t.ticket_id} className="hover:bg-slate-50">
                      <td className="py-3 px-4 font-mono text-xs font-bold text-blue-700">{t.ticket_id}</td>
                      <td className="py-3 px-4">
                        <div className="font-medium text-slate-900">{t.title}</div>
                        <div className="text-xs text-slate-500">
                          {t.building_name} • {t.floor_code}
                        </div>
                      </td>
                      <td className="py-3 px-4 text-slate-700">{t.category_name}</td>
                      <td className="py-3 px-4">
                        <PriorityBadge priority={t.priority} />
                      </td>
                      <td className="py-3 px-4">
                        <div className="flex items-center gap-1.5 flex-wrap">
                          <StatusBadge status={t.status} />
                          <OverdueBadge isOverdue={t.is_overdue} />
                        </div>
                      </td>
                      <td className="py-3 px-4 text-slate-700">{t.technician_name || "Awaiting Assignment"}</td>
                      <td className="py-3 px-4 text-xs text-slate-600">{t.sla_due_at}</td>
                      <td className="py-3 px-4 text-right">
                        <button
                          type="button"
                          onClick={() => onOpenTicket(t.ticket_id)}
                          className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-semibold text-blue-700 bg-blue-50 hover:bg-blue-100 rounded-lg transition"
                        >
                          <Eye className="w-3.5 h-3.5" /> Track
                        </button>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
