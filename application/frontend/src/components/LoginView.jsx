import React, { useState } from "react";
import { Building2, Lock, Mail, ShieldCheck } from "lucide-react";
import { apiRequest } from "../api";

const DEMO_ACCOUNTS = [
  { role: "Employee", name: "Priya Nair", email: "employee@apexprop.sim", desc: "Submit requests & track status" },
  { role: "Coordinator", name: "Ananya Sharma", email: "coordinator@apexprop.sim", desc: "Triage queue & assign technicians" },
  { role: "Technician", name: "Vikram Rao (HVAC)", email: "tech.vikram@apexprop.sim", desc: "Update repair status & resolve" },
  { role: "Manager", name: "Meera Deshmukh", email: "manager@apexprop.sim", desc: "SLA KPIs & trend analytics" },
  { role: "Admin", name: "Arjun Mehta", email: "admin@apexprop.sim", desc: "Manage users, categories & SLA" },
];

export default function LoginView({ onLoginSuccess }) {
  const [email, setEmail] = useState("employee@apexprop.sim");
  const [password, setPassword] = useState("Demo@123");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const data = await apiRequest("/auth/login", {
        method: "POST",
        body: JSON.stringify({ email, password }),
      });
      onLoginSuccess(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function fillAccount(acc) {
    setEmail(acc.email);
    setPassword("Demo@123");
    setError("");
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-blue-950 flex items-center justify-center p-4">
      <div className="max-w-5xl w-full grid md:grid-cols-2 gap-6 items-stretch">
        {/* Left Brand & Demo Credentials Card */}
        <div className="bg-white/10 backdrop-blur-md border border-white/15 rounded-2xl p-6 text-white flex flex-col justify-between">
          <div>
            <div className="flex items-center gap-3 mb-4">
              <div className="p-2.5 bg-blue-600 rounded-xl">
                <Building2 className="w-7 h-7 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold tracking-tight">Smart Building Service Management</h1>
                <p className="text-xs text-blue-200">Apex Commercial Properties Pvt. Ltd. (Simulated Portfolio)</p>
              </div>
            </div>
            <p className="text-sm text-slate-200 leading-relaxed mb-5">
              Centralized facilities maintenance portal replacing informal calls and spreadsheets with structured intake,
              SLA governance, technician dispatch, and executive analytics.
            </p>

            <div className="bg-slate-950/40 rounded-xl p-4 border border-white/10">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs font-semibold uppercase tracking-wider text-blue-300">
                  Demo Role Accounts (Click to Fill)
                </span>
                <span className="text-xs text-slate-300 font-mono">PW: Demo@123</span>
              </div>
              <div className="space-y-2">
                {DEMO_ACCOUNTS.map((acc) => (
                  <button
                    key={acc.email}
                    type="button"
                    onClick={() => fillAccount(acc)}
                    className={`w-full text-left px-3 py-2 rounded-lg border transition flex items-center justify-between ${
                      email === acc.email
                        ? "bg-blue-600/30 border-blue-400 text-white"
                        : "bg-white/5 border-white/10 text-slate-200 hover:bg-white/10"
                    }`}
                  >
                    <div>
                      <div className="text-xs font-bold">{acc.role} — {acc.name}</div>
                      <div className="text-[11px] text-slate-300">{acc.desc}</div>
                    </div>
                    <span className="text-[11px] font-mono text-blue-200">{acc.email}</span>
                  </button>
                ))}
              </div>
            </div>
          </div>

          <div className="mt-5 pt-4 border-t border-white/10 text-[11px] text-slate-300">
            Disclaimer: Fictional simulated case study containing 1,250 synthetic maintenance records.
          </div>
        </div>

        {/* Right Login Form */}
        <div className="bg-white rounded-2xl shadow-2xl p-8 flex flex-col justify-center">
          <div className="flex items-center gap-2 text-blue-600 text-xs font-semibold uppercase tracking-wider mb-2">
            <ShieldCheck className="w-4 h-4" />
            Role-Based Portal Sign In
          </div>
          <h2 className="text-2xl font-bold text-slate-900 mb-1">Welcome back</h2>
          <p className="text-sm text-slate-500 mb-6">Sign in with your organization credentials to continue.</p>

          {error && (
            <div className="mb-4 p-3 rounded-lg bg-red-50 border border-red-200 text-red-700 text-sm">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Email Address</label>
              <div className="relative">
                <Mail className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full pl-10 pr-3 py-2.5 border border-slate-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
                  placeholder="name@apexprop.sim"
                />
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Password</label>
              <div className="relative">
                <Lock className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
                <input
                  type="password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="w-full pl-10 pr-3 py-2.5 border border-slate-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
                  placeholder="Enter password"
                />
              </div>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-2.5 px-4 bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white font-semibold rounded-lg text-sm transition shadow-sm"
            >
              {loading ? "Signing in..." : "Sign In to SBSM Portal"}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
