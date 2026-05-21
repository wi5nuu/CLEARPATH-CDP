import { Bell } from 'lucide-react';
import { useAuthStore } from '../../store/authStore';

export default function Topbar() {
  const { user } = useAuthStore();
  
  return (
    <header className="h-16 bg-white/50 backdrop-blur-md border-b border-slate-200 flex items-center justify-between px-8 relative z-20">
      <div className="font-semibold text-slate-700">
        Company: <span className="text-brand-600">{user?.company_name || 'Loading...'}</span>
      </div>
      <div className="flex items-center gap-4">
        <button className="relative p-2 text-slate-400 hover:text-brand-500 transition-colors">
          <Bell className="w-5 h-5" />
          <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-rose-500 rounded-full border-2 border-white" />
        </button>
      </div>
    </header>
  );
}
