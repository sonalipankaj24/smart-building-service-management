import React, { useEffect, useState } from "react";
import { Shield, Users, Tags, Clock } from "lucide-react";
import { apiRequest } from "../api";

export default function AdminConsole({ onMetaChanged }) {
  const [subTab, setSubTab] = useState("users");
  const [users, setUsers] = useState([]);
  const [categories, setCategories] = useState([]);
  const [slaRules, setSlaRules] = useState([]);
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  // New user form
  const [uName, setUName] = useState("");
  const [uEmail, setUEmail] = useState("");
  const [uPass, setUPass] = useState("Demo@123");
  const [uRole, setURole] = useState("Employee");
  const [uDept, setUDept] = useState("");
  const [uSpec, setUSpec] = useState("General Building Maintenance");

  // New category form
  const [cName, setCName] = useState("");
  const [cDesc, setCDesc] = useState("");

  async function loadAll() {
    try {
      const [uRes, cRes, sRes] = await Promise.all([
        apiRequest("/admin/users"),
        apiRequest("/admin/categories"),
        apiRequest("/admin/sla-rules"),
      ]);
      setUsers(uRes.users || []);
      setCategories(cRes.categories || []);
      setSlaRules(sRes.sla_rules || []);
    } catch (e) {
      setErr(e.message);
    }
  }

  useEffect(() => {
    loadAll();
  }, []);

  async function handleCreateUser(e) {
    e.preventDefault();
    setErr("");
    try {
      const res = await apiRequest("/admin/users", {
        method: "POST",
        body: JSON.stringify({
          full_name: uName,
          email: uEmail,
          password: uPass,
          role: uRole,
          department: uDept,
          specialty: uSpec,
        }),
      });
      setMsg(res.message);
      setUName("");
      setUEmail("");
      setUDept("");
      loadAll();
    } catch (e2) {
      setErr(e2.message);
    }
  }

  async function toggleUserActive(u) {
    setErr("");
    try {
      await apiRequest(`/admin/users/${u.user_id}`, {
        method: "PATCH",
        body: JSON.stringify({ is_active: u.is_active === 1 ? 0 : 1 }),
      });
      setMsg(`Updated account status for ${u.full_name}.`);
      loadAll();
    } catch (e) {
      setErr(e.message);
    }
  }

  async function handleCreateCategory(e) {
    e.preventDefault();
    setErr("");
    try {
      const res = await apiRequest("/admin/categories", {
        method: "POST",
        body: JSON.stringify({ category_name: cName, description: cDesc }),
      });
      setMsg(res.message);
      setCName("");
      setCDesc("");
      loadAll();
      if (onMetaChanged) onMetaChanged();
    } catch (e2) {
      setErr(e2.message);
    }
  }

  async function toggleCategoryActive(c) {
    setErr("");
    try {
      await apiRequest(`/admin/categories/${c.category_id}`, {
        method: "PATCH",
        body: JSON.stringify({ is_active: c.is_active === 1 ? 0 : 1 }),
      });
      setMsg(`Updated category ${c.category_name}.`);
      loadAll();
      if (onMetaChanged) onMetaChanged();
    } catch (e) {
      setErr(e.message);
    }
  }

  async function handleSaveSLA(rule) {
    setErr("");
    try {
      const res = await apiRequest(`/admin/sla-rules/${rule.priority}`, {
        method: "PATCH",
        body: JSON.stringify({
          assignment_sla_hours: Number(rule.assignment_sla_hours),
          resolution_sla_hours: Number(rule.resolution_sla_hours),
          description: rule.description,
        }),
      });
      setMsg(res.message);
      loadAll();
      if (onMetaChanged) onMetaChanged();
    } catch (e) {
      setErr(e.message);
    }
  }

  function updateLocalRule(priority, field, val) {
    setSlaRules((prev) =>
      prev.map((r) => (r.priority === priority ? { ...r, [field]: val } : r))
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-900 flex items-center gap-2">
            <Shield className="w-5 h-5 text-blue-600" /> System Administration
          </h2>
          <p className="text-sm text-slate-500">Manage users & roles, maintenance categories, and SLA policy thresholds.</p>
        </div>

        <div className="inline-flex rounded-xl bg-slate-200/70 p-1">
          <button
            type="button"
            onClick={() => setSubTab("users")}
            className={`flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-sm font-semibold transition ${
              subTab === "users" ? "bg-white text-blue-700 shadow-sm" : "text-slate-600"
            }`}
          >
            <Users className="w-4 h-4" /> Users & Roles
          </button>
          <button
            type="button"
            onClick={() => setSubTab("categories")}
            className={`flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-sm font-semibold transition ${
              subTab === "categories" ? "bg-white text-blue-700 shadow-sm" : "text-slate-600"
            }`}
          >
            <Tags className="w-4 h-4" /> Categories
          </button>
          <button
            type="button"
            onClick={() => setSubTab("sla")}
            className={`flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-sm font-semibold transition ${
              subTab === "sla" ? "bg-white text-blue-700 shadow-sm" : "text-slate-600"
            }`}
          >
            <Clock className="w-4 h-4" /> SLA Rules
          </button>
        </div>
      </div>

      {msg && (
        <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-sm flex justify-between">
          <span>{msg}</span>
          <button type="button" onClick={() => setMsg("")} className="font-bold">×</button>
        </div>
      )}
      {err && (
        <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-red-800 text-sm flex justify-between">
          <span>{err}</span>
          <button type="button" onClick={() => setErr("")} className="font-bold">×</button>
        </div>
      )}

      {subTab === "users" && (
        <div className="grid lg:grid-cols-3 gap-6">
          <form onSubmit={handleCreateUser} className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-3 h-fit">
            <h3 className="font-bold text-slate-900 text-sm">Add New User</h3>
            <input
              type="text"
              required
              placeholder="Full Name"
              value={uName}
              onChange={(e) => setUName(e.target.value)}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
            />
            <input
              type="email"
              required
              placeholder="Email (e.g., user@apexprop.sim)"
              value={uEmail}
              onChange={(e) => setUEmail(e.target.value)}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
            />
            <input
              type="password"
              required
              minLength={6}
              placeholder="Initial Password"
              value={uPass}
              onChange={(e) => setUPass(e.target.value)}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
            />
            <select
              value={uRole}
              onChange={(e) => setURole(e.target.value)}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
            >
              <option value="Employee">Employee</option>
              <option value="Coordinator">Coordinator</option>
              <option value="Technician">Technician</option>
              <option value="Manager">Manager</option>
              <option value="Admin">Admin</option>
            </select>
            <input
              type="text"
              placeholder="Department"
              value={uDept}
              onChange={(e) => setUDept(e.target.value)}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
            />
            {uRole === "Technician" && (
              <input
                type="text"
                placeholder="Technician Specialty"
                value={uSpec}
                onChange={(e) => setUSpec(e.target.value)}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
              />
            )}
            <button type="submit" className="w-full py-2 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-lg text-sm">
              Create User
            </button>
          </form>

          <div className="lg:col-span-2 bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="bg-slate-50 border-b border-slate-200 text-xs font-semibold uppercase text-slate-500">
                    <th className="py-3 px-4">Name</th>
                    <th className="py-3 px-4">Role</th>
                    <th className="py-3 px-4">Department / Specialty</th>
                    <th className="py-3 px-4">Status</th>
                    <th className="py-3 px-4 text-right">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {users.map((u) => (
                    <tr key={u.user_id}>
                      <td className="py-3 px-4">
                        <div className="font-medium text-slate-900">{u.full_name}</div>
                        <div className="text-xs text-slate-500">{u.email}</div>
                      </td>
                      <td className="py-3 px-4 font-semibold text-xs text-indigo-700">{u.role}</td>
                      <td className="py-3 px-4 text-xs text-slate-600">{u.specialty || u.department || "-"}</td>
                      <td className="py-3 px-4">
                        <span className={`px-2 py-0.5 rounded-full text-xs font-semibold ${u.is_active ? "bg-emerald-100 text-emerald-800" : "bg-slate-200 text-slate-600"}`}>
                          {u.is_active ? "Active" : "Inactive"}
                        </span>
                      </td>
                      <td className="py-3 px-4 text-right">
                        <button
                          type="button"
                          onClick={() => toggleUserActive(u)}
                          className="text-xs font-semibold px-2.5 py-1 rounded-lg border border-slate-300 hover:bg-slate-100"
                        >
                          {u.is_active ? "Deactivate" : "Activate"}
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {subTab === "categories" && (
        <div className="grid lg:grid-cols-3 gap-6">
          <form onSubmit={handleCreateCategory} className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-3 h-fit">
            <h3 className="font-bold text-slate-900 text-sm">Add Issue Category</h3>
            <input
              type="text"
              required
              placeholder="Category Name"
              value={cName}
              onChange={(e) => setCName(e.target.value)}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
            />
            <textarea
              rows={3}
              placeholder="Description"
              value={cDesc}
              onChange={(e) => setCDesc(e.target.value)}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
            />
            <button type="submit" className="w-full py-2 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-lg text-sm">
              Add Category
            </button>
          </form>

          <div className="lg:col-span-2 bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="bg-slate-50 border-b border-slate-200 text-xs font-semibold uppercase text-slate-500">
                  <th className="py-3 px-4">ID</th>
                  <th className="py-3 px-4">Category</th>
                  <th className="py-3 px-4">Status</th>
                  <th className="py-3 px-4 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {categories.map((c) => (
                  <tr key={c.category_id}>
                    <td className="py-3 px-4 font-mono text-xs font-bold">{c.category_id}</td>
                    <td className="py-3 px-4">
                      <div className="font-medium text-slate-900">{c.category_name}</div>
                      <div className="text-xs text-slate-500">{c.description}</div>
                    </td>
                    <td className="py-3 px-4">
                      <span className={`px-2 py-0.5 rounded-full text-xs font-semibold ${c.is_active ? "bg-emerald-100 text-emerald-800" : "bg-slate-200 text-slate-600"}`}>
                        {c.is_active ? "Active" : "Disabled"}
                      </span>
                    </td>
                    <td className="py-3 px-4 text-right">
                      <button
                        type="button"
                        onClick={() => toggleCategoryActive(c)}
                        className="text-xs font-semibold px-2.5 py-1 rounded-lg border border-slate-300 hover:bg-slate-100"
                      >
                        {c.is_active ? "Disable" : "Enable"}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {subTab === "sla" && (
        <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="bg-slate-50 border-b border-slate-200 text-xs font-semibold uppercase text-slate-500">
                <th className="py-3 px-4">Priority</th>
                <th className="py-3 px-4">Assignment SLA (Hours)</th>
                <th className="py-3 px-4">Resolution SLA (Hours)</th>
                <th className="py-3 px-4">Policy Guidelines</th>
                <th className="py-3 px-4 text-right">Save</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {slaRules.map((r) => (
                <tr key={r.priority}>
                  <td className="py-3 px-4 font-bold text-slate-900">{r.priority}</td>
                  <td className="py-3 px-4">
                    <input
                      type="number"
                      min={1}
                      value={r.assignment_sla_hours}
                      onChange={(e) => updateLocalRule(r.priority, "assignment_sla_hours", e.target.value)}
                      className="w-24 px-2.5 py-1.5 border border-slate-300 rounded-lg text-sm"
                    />
                  </td>
                  <td className="py-3 px-4">
                    <input
                      type="number"
                      min={1}
                      value={r.resolution_sla_hours}
                      onChange={(e) => updateLocalRule(r.priority, "resolution_sla_hours", e.target.value)}
                      className="w-24 px-2.5 py-1.5 border border-slate-300 rounded-lg text-sm"
                    />
                  </td>
                  <td className="py-3 px-4">
                    <input
                      type="text"
                      value={r.description}
                      onChange={(e) => updateLocalRule(r.priority, "description", e.target.value)}
                      className="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg text-sm"
                    />
                  </td>
                  <td className="py-3 px-4 text-right">
                    <button
                      type="button"
                      onClick={() => handleSaveSLA(r)}
                      className="px-3 py-1.5 bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold rounded-lg"
                    >
                      Save Rule
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
