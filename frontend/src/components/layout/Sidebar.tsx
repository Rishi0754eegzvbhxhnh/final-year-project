import { Link, useLocation } from "react-router-dom";
import {
  LayoutDashboard,
  Map,
  AlertCircle,
  BarChart3,
  Settings,
  Users,
  X,
} from "lucide-react";
import { useAuth } from "@/lib/auth";
import { hasRole } from "@/lib/api";
import { cn } from "@/lib/utils";

interface NavItem {
  label: string;
  to: string;
  icon: React.ReactNode;
  minRole?: "user" | "engineer" | "admin";
  children?: NavItem[];
}

interface SidebarProps {
  open?: boolean;
  onClose?: () => void;
  className?: string;
}

const navItems: NavItem[] = [
  {
    label: "Dashboard",
    to: "/app",
    icon: <LayoutDashboard className="h-5 w-5" />,
  },
  {
    label: "Coverage Map",
    to: "/app/map",
    icon: <Map className="h-5 w-5" />,
  },
  {
    label: "Complaints",
    to: "/app/complaints",
    icon: <AlertCircle className="h-5 w-5" />,
  },
  {
    label: "Operator Desk",
    to: "/app/desk",
    icon: <Users className="h-5 w-5" />,
    minRole: "engineer",
  },
  {
    label: "Analytics",
    to: "/app/analytics",
    icon: <BarChart3 className="h-5 w-5" />,
  },
  {
    label: "Settings",
    to: "/app/settings",
    icon: <Settings className="h-5 w-5" />,
    minRole: "admin",
  },
];

export function Sidebar({ open = true, onClose, className }: SidebarProps) {
  const { user } = useAuth();
  const location = useLocation();

  const visibleItems = navItems.filter(
    (item) => !item.minRole || hasRole(user || null, item.minRole)
  );

  const isActive = (to: string) => {
    if (to === "/app") {
      return location.pathname === "/app" || location.pathname === "/app/";
    }
    return location.pathname.startsWith(to);
  };

  return (
    <>
      {/* Mobile Overlay */}
      {open && (
        <div
          className="fixed inset-0 z-40 bg-black/50 lg:hidden"
          onClick={onClose}
        />
      )}

      {/* Sidebar */}
      <aside
        className={cn(
          "fixed left-0 top-16 h-[calc(100vh-4rem)] w-64 bg-gray-50 dark:bg-zinc-900 border-r border-gray-200 dark:border-zinc-800 overflow-y-auto z-40 transition-transform duration-300 lg:translate-x-0",
          open ? "translate-x-0" : "-translate-x-full",
          className
        )}
      >
        {/* Mobile Header */}
        <div className="lg:hidden p-4 border-b border-gray-200 dark:border-zinc-800 flex items-center justify-between">
          <h2 className="font-bold text-gray-900 dark:text-white">Menu</h2>
          <button
            onClick={onClose}
            className="p-2 hover:bg-gray-200 dark:hover:bg-zinc-800 rounded-lg"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Navigation Items */}
        <nav className="p-4 space-y-2">
          {visibleItems.map((item) => (
            <div key={item.to}>
              <Link
                to={item.to}
                onClick={onClose}
                className={cn(
                  "flex items-center gap-3 px-4 py-3 rounded-lg font-medium transition-colors",
                  isActive(item.to)
                    ? "bg-blue-100 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400"
                    : "text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-zinc-800"
                )}
              >
                {item.icon}
                <span>{item.label}</span>
              </Link>
            </div>
          ))}
        </nav>

        {/* Footer */}
        <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-gray-200 dark:border-zinc-800 bg-white dark:bg-zinc-900/50">
          <p className="text-xs text-gray-500 dark:text-gray-400">
            SignalScout v1.0.0
          </p>
        </div>
      </aside>
    </>
  );
}
