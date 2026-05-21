import { motion } from 'framer-motion';
import { TrendingUp } from 'lucide-react';

export default function StatusChart({ stats }: { stats: any }) {
  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.6 }}
      className="bg-slate-900 rounded-2xl p-6 border border-slate-800 shadow-sm text-white relative overflow-hidden h-full flex flex-col"
    >
      <div className="absolute top-0 right-0 w-32 h-32 bg-brand-500/20 blur-2xl rounded-full" />
      
      <h2 className="text-lg font-bold flex items-center gap-2 mb-6 relative z-10 text-white">
        <TrendingUp className="w-5 h-5 text-brand-400" />
        Jalur Distribution
      </h2>

      <div className="space-y-6 relative z-10 flex-1">
        <div>
          <div className="flex justify-between text-sm mb-2">
            <span className="font-medium text-emerald-400">Jalur Hijau</span>
            <span className="text-slate-400">{Math.round((stats.jalur.Hijau / stats.approved) * 100) || 0}%</span>
          </div>
          <div className="w-full bg-slate-800 rounded-full h-2">
            <div className="bg-emerald-500 h-2 rounded-full" style={{ width: `${Math.round((stats.jalur.Hijau / stats.approved) * 100) || 0}%` }} />
          </div>
        </div>
        
        <div>
          <div className="flex justify-between text-sm mb-2">
            <span className="font-medium text-amber-400">Jalur Kuning</span>
            <span className="text-slate-400">{Math.round((stats.jalur.Kuning / stats.approved) * 100) || 0}%</span>
          </div>
          <div className="w-full bg-slate-800 rounded-full h-2">
            <div className="bg-amber-500 h-2 rounded-full" style={{ width: `${Math.round((stats.jalur.Kuning / stats.approved) * 100) || 0}%` }} />
          </div>
        </div>

        <div>
          <div className="flex justify-between text-sm mb-2">
            <span className="font-medium text-rose-400">Jalur Merah</span>
            <span className="text-slate-400">{Math.round((stats.jalur.Merah / stats.approved) * 100) || 0}%</span>
          </div>
          <div className="w-full bg-slate-800 rounded-full h-2">
            <div className="bg-rose-500 h-2 rounded-full" style={{ width: `${Math.round((stats.jalur.Merah / stats.approved) * 100) || 0}%` }} />
          </div>
        </div>
      </div>
      
      <div className="pt-6 border-t border-slate-800 relative z-10">
        <p className="text-xs text-slate-400 leading-relaxed">
          Distribution data based on CEISA API responses for the current month. High percentage of Jalur Hijau indicates good compliance standing.
        </p>
      </div>
    </motion.div>
  );
}
