import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Zap } from 'lucide-react';
import { useWebSocket } from '../hooks/useWebSocket';
import DeclarationTable from '../components/declaration/DeclarationTable';

const MOCK_DECLARATIONS = [
  { id: '1', aju: '050300260526ABCD1234', docType: 'PIB (20)', status: 'DRAFT', date: '2026-05-21 14:00', responses: [] },
  { id: '2', aju: '050300260526ABCD9982', docType: 'PIB (20)', status: 'SUBMITTING', date: '2026-05-21 12:30', responses: [] },
  { 
    id: '3', aju: '050300250526WXYZ5541', docType: 'PEB (30)', status: 'APPROVED_GREEN', date: '2026-05-20 16:45', 
    responses: [{ kode: 'ACC-01', desc: 'Selesai - SPPB', time: '2026-05-20 17:00' }]
  },
];

export default function DeclarationsPage() {
  const [declarations, setDeclarations] = useState(MOCK_DECLARATIONS);
  const [logs, setLogs] = useState<string[]>([]);
  const { messages } = useWebSocket();

  useEffect(() => {
    if (messages.length > 0) {
      const latestMsg = messages[messages.length - 1];
      if (latestMsg.type === 'CEISA_UPDATE') {
        setDeclarations(prev => {
          const exists = prev.find(d => d.id === latestMsg.payload.id);
          if (exists) {
            return prev.map(d => d.id === latestMsg.payload.id ? { ...d, status: latestMsg.payload.status, responses: latestMsg.payload.responses || d.responses } : d);
          }
          return prev;
        });
      } else if (latestMsg.type === 'CEISA_LOG') {
        setLogs(prev => [...prev, latestMsg.payload.message]);
      }
    }
  }, [messages]);

  return (
    <div className="space-y-8 h-full flex flex-col">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-slate-900 tracking-tight">CEISA Declarations</h1>
          <p className="text-slate-500 mt-1">Manage, validate, and submit PIB/PEB to CEISA 4.0 via Host-to-Host API.</p>
        </div>
        
        <button className="flex items-center gap-2 px-6 py-3 bg-slate-900 text-white rounded-xl hover:bg-slate-800 transition-colors shadow-lg font-medium">
          <Zap className="w-5 h-5 text-brand-400" />
          Auto-Build from OCR
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 flex-1 min-h-0">
        <div className="lg:col-span-2 bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden flex flex-col">
          <div className="p-4 border-b border-slate-100 bg-slate-50 flex items-center justify-between">
            <h2 className="font-bold text-slate-900">Active Declarations</h2>
          </div>
          <DeclarationTable declarations={declarations} setDeclarations={setDeclarations} />
        </div>

        <div className="bg-slate-900 rounded-2xl border border-slate-800 shadow-xl overflow-hidden flex flex-col text-slate-300">
          <div className="p-4 border-b border-slate-800 bg-slate-950 flex items-center justify-between">
            <h2 className="font-bold text-white flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
              CEISA Host-to-Host Log
            </h2>
          </div>
          
          <div className="flex-1 overflow-y-auto p-4 font-mono text-xs space-y-3">
            <div className="text-brand-400">{`> System initialized. Connected to CEISA Simulator.`}</div>
            <div className="text-slate-500">{`[${new Date().toLocaleTimeString()}] Listening for outgoing payloads...`}</div>
            
            {logs.map((log, idx) => (
              <div key={idx} className="text-brand-400">{`> ${log}`}</div>
            ))}
            
            {declarations.some(d => d.status === 'SUBMITTING') && (
              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-2">
                <div className="text-brand-400">{`> POST /openapi/document`}</div>
                <div className="text-slate-400 pl-4 border-l border-slate-700">
                  {`header: { "nomorAju": "050300260526ABCD9982", "kodeDokumen": "20", ... }`}<br/>
                  {`barang: [ { "posTarif": "85423100", ... } ]`}
                </div>
                <div className="text-amber-400 animate-pulse">{`> Awaiting CEISA response...`}</div>
              </motion.div>
            )}

            {declarations.some(d => d.status === 'APPROVED_GREEN' && d.id === '2') && (
              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-2">
                <div className="text-emerald-400">{`< HTTP 201 Created`}</div>
                <div className="text-slate-400 pl-4 border-l border-slate-700">
                  {`{ "kodeRespon": "ACC-01", "pesanRespon": "SPPB Diterbitkan", "kodeJalur": "H" }`}
                </div>
              </motion.div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
