import { motion } from 'framer-motion';

export default function StatCard({ title, value, icon: Icon, colorClass, delay }: any) {
  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay, duration: 0.5 }}
      className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm flex items-start gap-4 relative overflow-hidden group hover:shadow-md transition-all"
    >
      <div className={`p-4 rounded-xl ${colorClass}`}>
        <Icon className="w-6 h-6" />
      </div>
      <div>
        <p className="text-sm font-medium text-slate-500 mb-1">{title}</p>
        <h3 className="text-2xl font-bold text-slate-900">{value.toLocaleString()}</h3>
      </div>
      <div className={`absolute -right-6 -bottom-6 w-24 h-24 rounded-full opacity-10 group-hover:scale-150 transition-transform duration-500 ${colorClass.split(' ')[0].replace('bg-', 'bg-')}`} />
    </motion.div>
  );
}
