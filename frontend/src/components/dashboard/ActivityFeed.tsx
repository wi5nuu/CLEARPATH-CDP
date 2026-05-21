import { motion } from 'framer-motion';
import { Activity } from 'lucide-react';

export default function ActivityFeed({ activities }: { activities: any[] }) {
  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.5 }}
      className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm lg:col-span-2"
    >
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
          <Activity className="w-5 h-5 text-brand-500" />
          Recent System Activity
        </h2>
      </div>
      
      <div className="space-y-4">
        {activities.map((act) => (
          <div key={act.id} className="flex items-center gap-4 p-4 rounded-xl border border-slate-100 bg-slate-50/50 hover:bg-slate-50 transition-colors">
            <div className={`w-2 h-2 rounded-full ${act.type === 'Hijau' ? 'bg-emerald-500' : 'bg-amber-500'}`} />
            <div className="flex-1">
              <p className="text-sm font-medium text-slate-900">{act.text}</p>
              <p className="text-xs text-slate-500">System • {act.time}</p>
            </div>
            <span className={`px-3 py-1 ${act.type === 'Hijau' ? 'bg-emerald-100 text-emerald-700' : 'bg-amber-100 text-amber-700'} text-xs font-semibold rounded-full`}>
              Jalur {act.type}
            </span>
          </div>
        ))}
      </div>
    </motion.div>
  );
}
