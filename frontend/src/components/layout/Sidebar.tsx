import { NavLink } from 'react-router-dom';
import { useAuthStore } from '../../store/authStore';
import { useWebSocket, type WsStatus } from '../../hooks/useWebSocket';
import {
  LayoutDashboard,
  Files,
  FileCheck2,
  LogOut,
  Settings,
  Wifi,
  WifiOff,
  Loader2,
} from 'lucide-react';

const WsIndicator = ({ status }: { status: WsStatus }) => {
  const map: Record<WsStatus, { label: string; color: string; icon: React.ReactNode }> = {
    connected:    { label: 'Live',         color: 'text-emerald-400', icon: <Wifi className="w-3 h-3" /> },
    connecting:   { label: 'Connecting…',  color: 'text-amber-400',   icon: <Loader2 className="w-3 h-3 animate-spin" /> },
    disconnected: { label: 'Offline',      color: 'text-slate-500',   icon: <WifiOff className="w-3 h-3" /> },
    error:        { label: 'Error',        color: 'text-rose-400',    icon: <WifiOff className="w-3 h-3" /> },
  };
  const { label, color, icon } = map[status];
  return (
    <div className={`flex items-center gap-1.5 text-[10px] font-semibold tracking-widest uppercase ${color}`}>
      {icon}
      {label}
    </div>
  );
};

export default function Sidebar() {
  const { user, logout } = useAuthStore();
  const { status } = useWebSocket();

  const navLinkClass = ({ isActive }: { isActive: boolean }) =>
    `flex items-center gap-3 px-3 py-2.5 text-sm font-medium rounded-lg transition-colors group ${
      isActive
        ? 'bg-brand-500/10 text-brand-400 border border-brand-500/20'
        : 'text-slate-400 hover:bg-dark-800 hover:text-white'
    }`;

  return (
    <div className="w-64 bg-dark-900 text-slate-300 h-screen flex flex-col border-r border-dark-800 shrink-0">
      <div className="p-5 border-b border-dark-800 flex items-center gap-3">
        <div className="w-9 h-9 bg-gradient-to-br from-brand-500 to-indigo-600 rounded-xl flex items-center justify-center font-bold text-white text-sm shadow-lg shadow-brand-500/30">
          CP
        </div>
        <div>
          <h1 className="text-white font-bold tracking-wider text-sm">CLEARPATH</h1>
          <p className="text-[10px] text-brand-400 font-semibold tracking-widest">CDP ENGINE</p>
        </div>
      </div>

      <div className="px-5 py-3 border-b border-dark-800 flex items-center justify-between">
        <span className="text-[10px] text-slate-600 uppercase tracking-widest font-semibold">Realtime</span>
        <WsIndicator status={status} />
      </div>

      <nav className="flex-1 p-4 space-y-1 overflow-y-auto">
        <NavLink to="/" end className={navLinkClass}>
          {({ isActive }) => (
            <>
              <LayoutDashboard className={`w-5 h-5 transition-colors ${isActive ? 'text-brand-400' : 'text-slate-500 group-hover:text-brand-400'}`} />
              Dashboard
            </>
          )}
        </NavLink>
        <NavLink to="/documents" className={navLinkClass}>
          {({ isActive }) => (
            <>
              <Files className={`w-5 h-5 transition-colors ${isActive ? 'text-brand-400' : 'text-slate-500 group-hover:text-brand-400'}`} />
              OCR Documents
            </>
          )}
        </NavLink>
        <NavLink to="/declarations" className={navLinkClass}>
          {({ isActive }) => (
            <>
              <FileCheck2 className={`w-5 h-5 transition-colors ${isActive ? 'text-brand-400' : 'text-slate-500 group-hover:text-brand-400'}`} />
              CEISA Declarations
            </>
          )}
        </NavLink>
        {user?.role === 'ADMIN' && (
          <NavLink to="/admin" className={navLinkClass}>
            {({ isActive }) => (
              <>
                <Settings className={`w-5 h-5 transition-colors ${isActive ? 'text-brand-400' : 'text-slate-500 group-hover:text-brand-400'}`} />
                System Config
              </>
            )}
          </NavLink>
        )}
      </nav>

      <div className="p-4 border-t border-dark-800">
        <div className="flex items-center gap-3 px-3 py-2 mb-1 rounded-lg bg-dark-800/50">
          <div className="w-8 h-8 rounded-full bg-gradient-to-br from-brand-500 to-indigo-600 flex items-center justify-center text-xs text-white font-bold uppercase shrink-0">
            {user?.full_name?.substring(0, 2) || 'US'}
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-sm font-semibold text-white truncate">{user?.full_name}</p>
            <p className="text-xs text-slate-500 truncate">{user?.role}</p>
          </div>
        </div>
        <button
          onClick={logout}
          className="w-full flex items-center gap-3 px-3 py-2 text-sm font-medium rounded-lg text-red-400 hover:bg-red-500/10 hover:text-red-300 transition-colors mt-1"
        >
          <LogOut className="w-4 h-4" />
          Sign Out
        </button>
      </div>
    </div>
  );
}
