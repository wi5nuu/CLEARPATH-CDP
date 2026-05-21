import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { File, AlertCircle, CheckCircle, Loader2, Play } from 'lucide-react';
import { useWebSocket } from '../hooks/useWebSocket';
import { documentService } from '../services/documentService';
import DropZone from '../components/upload/DropZone';

export default function UploadPage() {
  const [documents, setDocuments] = useState([
    { id: '1', name: 'BOL_MSC_12345.pdf', type: 'BOL', status: 'OCR_COMPLETE', date: '2026-05-21 10:23' },
    { id: '2', name: 'INV_XYZ_998.pdf', type: 'INVOICE', status: 'UPLOADED', date: '2026-05-21 11:45' },
    { id: '3', name: 'PL_XYZ_998.jpg', type: 'PACKING_LIST', status: 'OCR_FAILED', date: '2026-05-21 11:47' }
  ]);
  const { messages } = useWebSocket();

  useEffect(() => {
    if (messages.length > 0) {
      const latestMsg = messages[messages.length - 1];
      if (latestMsg.type === 'DOCUMENT_UPDATE') {
        setDocuments(prev => {
          const exists = prev.find(d => d.id === latestMsg.payload.id);
          if (exists) {
            return prev.map(d => d.id === latestMsg.payload.id ? { ...d, status: latestMsg.payload.status } : d);
          } else {
            return [latestMsg.payload, ...prev];
          }
        });
      }
    }
  }, [messages]);

  const startOCR = async (id: string) => {
    setDocuments(prev => prev.map(d => d.id === id ? { ...d, status: 'OCR_PROCESSING' } : d));
    try {
      await documentService.startOCR(id);
    } catch (error) {
      console.error('OCR failed to start:', error);
      setDocuments(prev => prev.map(d => d.id === id ? { ...d, status: 'OCR_FAILED' } : d));
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'OCR_COMPLETE': return <CheckCircle className="w-5 h-5 text-emerald-500" />;
      case 'OCR_FAILED': return <AlertCircle className="w-5 h-5 text-rose-500" />;
      case 'OCR_PROCESSING': return <Loader2 className="w-5 h-5 text-brand-500 animate-spin" />;
      default: return <File className="w-5 h-5 text-slate-400" />;
    }
  };

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-slate-900 tracking-tight">Document Processing</h1>
        <p className="text-slate-500 mt-1">Upload B/L, Invoice, and Packing Lists for OCR data extraction.</p>
      </div>

      <DropZone onUploadSuccess={(doc) => {
        setDocuments(prev => [
          { id: doc.id.toString(), name: doc.filename, type: doc.document_type, status: doc.status, date: new Date().toLocaleString() },
          ...prev
        ]);
      }} />

      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="p-6 border-b border-slate-100 flex items-center justify-between">
          <h2 className="text-lg font-bold text-slate-900">Recent Documents</h2>
        </div>
        <div className="divide-y divide-slate-100">
          <AnimatePresence>
            {documents.map((doc, idx) => (
              <motion.div 
                key={doc.id}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: idx * 0.05 }}
                className="p-4 flex items-center gap-6 hover:bg-slate-50 transition-colors group"
              >
                <div className="w-12 h-12 bg-slate-100 rounded-xl flex items-center justify-center shrink-0">
                  {getStatusIcon(doc.status)}
                </div>
                
                <div className="flex-1 min-w-0">
                  <h4 className="font-semibold text-slate-900 truncate">{doc.name}</h4>
                  <div className="flex items-center gap-3 text-sm text-slate-500 mt-1">
                    <span className="font-medium px-2 py-0.5 bg-slate-100 rounded text-slate-600 text-xs">
                      {doc.type}
                    </span>
                    <span>{doc.date}</span>
                  </div>
                </div>

                <div className="flex items-center gap-3">
                  {doc.status === 'UPLOADED' && (
                    <button 
                      onClick={() => startOCR(doc.id)}
                      className="flex items-center gap-2 px-4 py-2 bg-brand-50 text-brand-600 hover:bg-brand-100 rounded-lg font-medium text-sm transition-colors"
                    >
                      <Play className="w-4 h-4" />
                      Start OCR
                    </button>
                  )}
                  {doc.status === 'OCR_COMPLETE' && (
                    <button className="px-4 py-2 bg-slate-900 text-white hover:bg-slate-800 rounded-lg font-medium text-sm transition-colors">
                      Review Data
                    </button>
                  )}
                  {doc.status === 'OCR_FAILED' && (
                    <button className="px-4 py-2 bg-rose-50 text-rose-600 hover:bg-rose-100 rounded-lg font-medium text-sm transition-colors">
                      Retry
                    </button>
                  )}
                </div>
              </motion.div>
            ))}
          </AnimatePresence>
        </div>
      </div>
    </div>
  );
}
