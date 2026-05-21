import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { FileText, CheckCircle2, Clock, AlertTriangle } from 'lucide-react';
import { useAuthStore } from '../store/authStore';
import { useWebSocket } from '../hooks/useWebSocket';

import StatCard from '../components/dashboard/StatCard';
import ActivityFeed from '../components/dashboard/ActivityFeed';
import StatusChart from '../components/dashboard/StatusChart';
import QuickUploadWidget from '../components/dashboard/QuickUploadWidget';

const MOCK_STATS = {
  total: 1248,
  pending: 45,
  approved: 1180,
  rejected: 23,
  jalur: { Hijau: 1050, Kuning: 85, Merah: 45 }
};

export default function DashboardPage() {
  const { user } = useAuthStore();
  const { messages } = useWebSocket();
  const [stats, setStats] = useState(MOCK_STATS);
  
  const [activities, setActivities] = useState([
    { id: 1, text: "SPPB Issued for AJU 050300260526ABCD123", time: "10 mins ago", type: "Hijau" },
    { id: 2, text: "SPPB Issued for AJU 050300260526ABCD223", time: "25 mins ago", type: "Kuning" },
    { id: 3, text: "Document Validation Success", time: "1 hour ago", type: "Hijau" }
  ]);

  useEffect(() => {
    if (messages.length > 0) {
      const latestMsg = messages[messages.length - 1];
      if (latestMsg.type === 'NOTIFICATION') {
         setActivities(prev => [{
            id: Date.now(), 
            text: latestMsg.payload.message || latestMsg.payload.title, 
            time: "Just now", 
            type: "Hijau" 
         }, ...prev].slice(0, 5));
         setStats(prev => ({...prev, total: prev.total + 1, approved: prev.approved + 1}));
      }
    }
  }, [messages]);

  return (
    <div className="space-y-8 pb-10">
      <div>
        <motion.h1 
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          className="text-3xl font-bold text-slate-900 tracking-tight"
        >
          Executive Summary
        </motion.h1>
        <motion.p 
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.1 }}
          className="text-slate-500 mt-1"
        >
          Welcome back, {user?.full_name}. Here is the overview of CEISA declarations.
        </motion.p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard title="Total Declarations" value={stats.total} icon={FileText} colorClass="bg-blue-100 text-blue-600" delay={0.1} />
        <StatCard title="Pending Approval" value={stats.pending} icon={Clock} colorClass="bg-amber-100 text-amber-600" delay={0.2} />
        <StatCard title="Approved (SPPB)" value={stats.approved} icon={CheckCircle2} colorClass="bg-emerald-100 text-emerald-600" delay={0.3} />
        <StatCard title="Rejected / Error" value={stats.rejected} icon={AlertTriangle} colorClass="bg-rose-100 text-rose-600" delay={0.4} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <ActivityFeed activities={activities} />
        </div>
        <div className="space-y-6 flex flex-col">
          <StatusChart stats={stats} />
          <QuickUploadWidget />
        </div>
      </div>
    </div>
  );
}
