import React, { useEffect, useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  LineChart,
  Line,
  Legend,
} from "recharts";
import { Activity, AlertOctagon, CheckCircle, Clock, Layers, ShieldAlert } from "lucide-react";
import { apiRequest } from "../api";

function KpiCard({ label, value, subtext, icon: Icon, accent }) {
  return (
    <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-sm">
      <div className="flex items-center justify-between mb-2">
        <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">{label}</span>
        <div className={`p-2 rounded-lg ${accent}`}>
          <Icon className="w-4 h-4" />
        </div>
      </div>
      <div className="text-2xl font-bold text-slate-900">{value}</div>
      {subtext && <div className="text-xs text-slate-500 mt-1">{subtext}</div>}
    </div>
  );
}

export default function ManagerDashboard({ meta }) {
  const [buildingId, setBuildingId] = useState("ALL");
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    async function load() {
      setLoading(true);
      try {
        const res = await apiRequest(`/analytics/dashboard?building_id=${buildingId}`);
        if (active) setData(res);
      } catch (err) {
        console.error(err);
      } finally {
        if (active) setLoading(false);
      }
    }
    load();
    return () => {
      active = false;
    };
  }, [buildingId]);

  if (loading && !data) {
    return <div className="py-12 text-center text-slate-500">Loading management analytics...</div>;
  }

  const kpis = data?.kpis || {};

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-900">Facilities Management KPI Dashboard</h2>
          <p className="text-sm text-slate-500">
            Real-time operational metrics, SLA compliance, workload balance, and multi-building trends (Synthetic Baseline).
          </p>
        </div>
        <select
          value={buildingId}
          onChange={(e) => setBuildingId(e.target.value)}
          className="px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white shadow-sm"
        >
          <option value="ALL">All Portfolio Buildings</option>
          {(meta?.buildings || []).map((b) => (
            <option key={b.building_id} value={b.building_id}>
              {b.building_name}
            </option>
          ))}
        </select>
      </div>

      {/* KPI Strip */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <KpiCard
          label="Total Requests"
          value={kpis.total_requests ?? 0}
          subtext={`Closed: ${kpis.closed_requests ?? 0} | Open: ${kpis.open_requests ?? 0}`}
          icon={Layers}
          accent="bg-blue-50 text-blue-600"
        />
        <KpiCard
          label="SLA Compliance"
          value={`${kpis.sla_compliance_pct ?? 0}%`}
          subtext="Target Goal: >= 90%"
          icon={CheckCircle}
          accent="bg-emerald-50 text-emerald-600"
        />
        <KpiCard
          label="Avg Assignment / Resolution"
          value={`${kpis.avg_assignment_hours ?? 0}h / ${kpis.avg_resolution_hours ?? 0}h`}
          subtext="Target: <= 2.0h assign / <= 18.0h resolve"
          icon={Clock}
          accent="bg-indigo-50 text-indigo-600"
        />
        <KpiCard
          label="Overdue / Critical Backlog"
          value={`${kpis.active_overdue_requests ?? 0} / ${kpis.critical_backlog ?? 0}`}
          subtext={`Total Historical Breaches: ${kpis.overdue_requests ?? 0}`}
          icon={ShieldAlert}
          accent="bg-red-50 text-red-600"
        />
      </div>

      {/* Charts Row 1 */}
      <div className="grid lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
          <h3 className="text-sm font-bold text-slate-900 mb-4 flex items-center gap-2">
            <Activity className="w-4 h-4 text-blue-600" /> Monthly Ticket Volume & Closed Trend
          </h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={data?.monthly_trends || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="month" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="total_requests" name="Total Tickets" stroke="#2563eb" strokeWidth={2.5} />
                <Line type="monotone" dataKey="closed_requests" name="Closed Tickets" stroke="#10b981" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
          <h3 className="text-sm font-bold text-slate-900 mb-4 flex items-center gap-2">
            <AlertOctagon className="w-4 h-4 text-emerald-600" /> SLA Compliance % by Priority
          </h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data?.sla_by_priority || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="priority" tick={{ fontSize: 12 }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="sla_compliance_pct" name="SLA Compliance %" fill="#10b981" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Charts Row 2 */}
      <div className="grid lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
          <h3 className="text-sm font-bold text-slate-900 mb-4">Building-wise Maintenance Volume</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data?.building_volume || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="building_name" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend />
                <Bar dataKey="total_requests" name="Total Requests" fill="#3b82f6" radius={[6, 6, 0, 0]} />
                <Bar dataKey="open_requests" name="Open Backlog" fill="#f59e0b" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
          <h3 className="text-sm font-bold text-slate-900 mb-4">Category-wise Maintenance Volume</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data?.category_volume || []} layout="vertical" margin={{ left: 30 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis type="number" tick={{ fontSize: 11 }} />
                <YAxis type="category" dataKey="category_name" width={150} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="total_requests" name="Requests" fill="#6366f1" radius={[0, 6, 6, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Technician Workload Table */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-200">
          <h3 className="text-sm font-bold text-slate-900">Technician Workload & SLA Performance</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-sm">
            <thead>
              <tr className="bg-slate-50 border-b border-slate-200 text-xs font-semibold uppercase text-slate-500">
                <th className="py-3 px-4">Tech ID</th>
                <th className="py-3 px-4">Technician</th>
                <th className="py-3 px-4">Primary Specialty</th>
                <th className="py-3 px-4">Active Queue</th>
                <th className="py-3 px-4">Completed</th>
                <th className="py-3 px-4">Total Assigned</th>
                <th className="py-3 px-4">SLA Compliance %</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {(data?.technician_workload || []).map((row) => (
                <tr key={row.technician_id} className="hover:bg-slate-50">
                  <td className="py-3 px-4 font-mono text-xs font-bold text-slate-700">{row.technician_id}</td>
                  <td className="py-3 px-4 font-medium text-slate-900">{row.technician_name}</td>
                  <td className="py-3 px-4 text-slate-600">{row.specialty}</td>
                  <td className="py-3 px-4 font-bold text-amber-700">{row.active_assigned}</td>
                  <td className="py-3 px-4 text-emerald-700 font-medium">{row.completed_tickets}</td>
                  <td className="py-3 px-4 font-semibold text-slate-900">{row.total_assigned}</td>
                  <td className="py-3 px-4 font-bold text-blue-700">{row.sla_compliance_pct ?? 0}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
