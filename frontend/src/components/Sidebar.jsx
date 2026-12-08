import { NavLink, useNavigate } from "react-router-dom";
import {
  Briefcase,
  History,
  LayoutDashboard,
  LogOut,
  MapPinPlus,
  Sparkles,
  UserCircle,
  X,
} from "lucide-react";
import { useAuth } from "../hooks/useAuth";

export default function Sidebar({ open = false, onClose = () => {} }) {
  const { logout } = useAuth();
  const navigate = useNavigate();

  const items = [
    { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
    { to: "/plan-trip", label: "Plan a Trip", icon: MapPinPlus },
    { to: "/travel-results", label: "AI Results", icon: Sparkles },
    { to: "/trips", label: "My Trips", icon: Briefcase },
    { to: "/trips#history", label: "Travel History", icon: History },
    { to: "/profile", label: "Profile", icon: UserCircle },
  ];

  const handleLogout = async () => {
    await logout();
    onClose();
    navigate("/login");
  };

  return (
    <>
      {open && (
        <div
          className="fixed inset-0 z-40 bg-slate-900/40 backdrop-blur-sm lg:hidden"
          onClick={onClose}
        />
      )}
      <aside
        className={`fixed inset-y-0 left-0 z-50 w-64 transform border-r border-slate-200 bg-white transition-transform duration-200 lg:static lg:z-auto lg:block lg:translate-x-0 ${
          open ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="flex h-16 items-center justify-between border-b border-slate-100 px-5 lg:hidden">
          <span className="text-sm font-bold text-navy-900">Navigation</span>
          <button
            type="button"
            onClick={onClose}
            className="rounded-lg p-1.5 text-slate-500 hover:bg-slate-100"
            aria-label="Close sidebar"
          >
            <X className="h-5 w-5" />
          </button>
        </div>
        <div className="flex h-full flex-col justify-between p-4">
          <nav className="space-y-1">
            {items.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  onClick={onClose}
                  className={({ isActive }) =>
                    `flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium transition ${
                      isActive && !item.to.includes("#")
                        ? "bg-navy-800 text-white shadow-sm"
                        : "text-slate-600 hover:bg-slate-100 hover:text-navy-900"
                    }`
                  }
                >
                  <Icon className="h-4 w-4 shrink-0" />
                  <span>{item.label}</span>
                </NavLink>
              );
            })}
          </nav>

          <button
            type="button"
            onClick={handleLogout}
            className="mt-6 flex w-full items-center gap-3 rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm font-medium text-slate-700 transition hover:bg-red-50 hover:text-red-700"
          >
            <LogOut className="h-4 w-4" />
            <span>Logout</span>
          </button>
        </div>
      </aside>
    </>
  );
}
