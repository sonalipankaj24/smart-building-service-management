import React, { useEffect, useState } from "react";
import { Bell, Building2, LogOut } from "lucide-react";
import { apiRequest, getStoredAuth, setStoredAuth } from "./api";
import LoginView from "./components/LoginView";
import EmployeePortal from "./components/EmployeePortal";
import CoordinatorWorkbench from "./components/CoordinatorWorkbench";
import TechnicianConsole from "./components/TechnicianConsole";
import ManagerDashboard from "./components/ManagerDashboard";
import AdminConsole from "./components/AdminConsole";
import TicketDetailModal from "./components/TicketDetailModal";

const DEFAULT_TAB_BY_ROLE = {
  Employee: "employee",
  Coordinator: "coordinator",
  Technician: "technician",
  Manager: "manager",
  Admin: "admin",
};

export default function App() {
  const [auth, setAuth] = useState(() => getStoredAuth());
  const [meta, setMeta] = useState(null);
  const [activeTab, setActiveTab] = useState("");
  const [modalTicketId, setModalTicketId] = useState(null);
  const [notifications, setNotifications] = useState([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [showNotifMenu, setShowNotifMenu] = useState(false);

  async function loadMeta() {
    try {
      const m = await apiRequest("/meta");
      setMeta(m);
    } catch (err) {
      console.error(err);
    }
  }

  async function loadNotifications() {
    try {
      const n = await apiRequest("/notifications");
      setNotifications(n.notifications || []);
      setUnreadCount(n.unread_count || 0);
    } catch {
      // ignore if logged out
    }
  }

  useEffect(() => {
    if (auth?.access_token) {
      setActiveTab(DEFAULT_TAB_BY_ROLE[auth.user.role] || "employee");
      loadMeta();
      loadNotifications();
    }
  }, [auth?.access_token]);

  function handleLoginSuccess(loginData) {
    setStoredAuth(loginData);
    setAuth(loginData);
  }

  function handleLogout() {
    setStoredAuth(null);
    setAuth(null);
    setMeta(null);
    setActiveTab("");
  }

  async function handleReadNotif(id) {
    await apiRequest(`/notifications/${id}/read`, { method: "PATCH" });
    loadNotifications();
  }

  if (!auth?.access_token) {
    return <LoginView onLoginSuccess={handleLoginSuccess} />;
  }

  const role = auth.user.role;
  const availableTabs = [];
  if (["Employee", "Coordinator", "Admin"].includes(role)) {
    availableTabs.push({ id: "employee", label: "Request Portal" });
  }
  if (["Coordinator", "Admin"].includes(role)) {
    availableTabs.push({ id: "coordinator", label: "Coordinator Queue" });
  }
  if (role === "Technician") {
    availableTabs.push({ id: "technician", label: "My Tasks" });
  }
  if (["Manager", "Coordinator", "Admin"].includes(role)) {
    availableTabs.push({ id: "manager", label: "KPI Analytics" });
  }
  if (role === "Admin") {
    availableTabs.push({ id: "admin", label: "Administration" });
  }

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      {/* Top Navbar */}
      <header className="bg-slate-900 text-white border-b border-slate-800 sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-blue-600 rounded-lg">
              <Building2 className="w-5 h-5 text-white" />
            </div>
            <div>
              <div className="font-bold text-sm sm:text-base leading-tight">SBSM Portal</div>
              <div className="text-[11px] text-slate-400">Apex Commercial Properties (Simulated)</div>
            </div>
          </div>

          {/* Role-filtered navigation tabs */}
          <nav className="hidden md:flex items-center gap-1">
            {availableTabs.map((t) => (
              <button
                key={t.id}
                type="button"
                onClick={() => setActiveTab(t.id)}
                className={`px-3.5 py-2 rounded-lg text-sm font-medium transition ${
                  activeTab === t.id ? "bg-blue-600 text-white" : "text-slate-300 hover:bg-slate-800 hover:text-white"
                }`}
              >
                {t.label}
              </button>
            ))}
          </nav>

          <div className="flex items-center gap-3 relative">
            {/* Notification Bell */}
            <button
              type="button"
              onClick={() => setShowNotifMenu((s) => !s)}
              className="relative p-2 rounded-lg text-slate-300 hover:bg-slate-800 hover:text-white transition"
              aria-label="Notifications"
            >
              <Bell className="w-5 h-5" />
              {unreadCount > 0 && (
                <span className="absolute -top-0.5 -right-0.5 w-4 h-4 rounded-full bg-red-500 text-[10px] font-bold flex items-center justify-center text-white">
                  {unreadCount}
                </span>
              )}
            </button>

            {showNotifMenu && (
              <div className="absolute right-0 top-12 w-80 bg-white text-slate-900 rounded-xl shadow-2xl border border-slate-200 z-50 overflow-hidden">
                <div className="px-4 py-2.5 bg-slate-50 border-b border-slate-200 font-bold text-xs uppercase text-slate-600 flex justify-between">
                  <span>Notifications</span>
                  <span>{unreadCount} unread</span>
                </div>
                <div className="max-h-72 overflow-y-auto divide-y divide-slate-100">
                  {notifications.length === 0 ? (
                    <div className="p-4 text-xs text-slate-500 text-center">No notifications yet.</div>
                  ) : (
                    notifications.map((n) => (
                      <div
                        key={n.notification_id}
                        onClick={() => {
                          if (!n.is_read) handleReadNotif(n.notification_id);
                          if (n.ticket_id) {
                            setModalTicketId(n.ticket_id);
                            setShowNotifMenu(false);
                          }
                        }}
                        className={`p-3 text-xs cursor-pointer hover:bg-slate-50 ${n.is_read ? "opacity-70" : "bg-blue-50/40 font-medium"}`}
                      >
                        <div className="font-bold text-slate-900">{n.title}</div>
                        <div className="text-slate-600 mt-0.5">{n.message}</div>
                        <div className="text-[10px] text-slate-400 mt-1">{n.created_at}</div>
                      </div>
                    ))
                  )}
                </div>
              </div>
            )}

            <div className="hidden sm:block text-right">
              <div className="text-xs font-bold text-white">{auth.user.full_name}</div>
              <div className="text-[11px] text-blue-300">{auth.user.role}</div>
            </div>

            <button
              type="button"
              onClick={handleLogout}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-slate-200 transition"
            >
              <LogOut className="w-3.5 h-3.5" /> Sign Out
            </button>
          </div>
        </div>

        {/* Mobile Tab Strip */}
        {availableTabs.length > 1 && (
          <div className="md:hidden px-4 pb-2 flex gap-2 overflow-x-auto">
            {availableTabs.map((t) => (
              <button
                key={t.id}
                type="button"
                onClick={() => setActiveTab(t.id)}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold whitespace-nowrap ${
                  activeTab === t.id ? "bg-blue-600 text-white" : "bg-slate-800 text-slate-300"
                }`}
              >
                {t.label}
              </button>
            ))}
          </div>
        )}
      </header>

      {/* Main Content */}
      <main className="max-w-7xl w-full mx-auto px-4 sm:px-6 py-6 flex-1">
        {activeTab === "employee" && <EmployeePortal meta={meta} onOpenTicket={setModalTicketId} />}
        {activeTab === "coordinator" && <CoordinatorWorkbench meta={meta} onOpenTicket={setModalTicketId} />}
        {activeTab === "technician" && <TechnicianConsole user={auth.user} onOpenTicket={setModalTicketId} />}
        {activeTab === "manager" && <ManagerDashboard meta={meta} />}
        {activeTab === "admin" && <AdminConsole onMetaChanged={loadMeta} />}
      </main>

      {modalTicketId && (
        <TicketDetailModal
          ticketId={modalTicketId}
          userRole={role}
          onClose={() => setModalTicketId(null)}
          onUpdated={() => {
            loadNotifications();
          }}
        />
      )}
    </div>
  );
}
