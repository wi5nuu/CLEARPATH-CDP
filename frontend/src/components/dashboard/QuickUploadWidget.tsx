import { motion } from 'framer-motion';
import { UploadCloud, FileText } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

export default function QuickUploadWidget() {
  const navigate = useNavigate();

  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.7 }}
      className="bg-brand-50 rounded-2xl p-6 border border-brand-100 shadow-sm flex flex-col justify-center items-center text-center cursor-pointer hover:bg-brand-100 transition-colors h-full"
      onClick={() => navigate('/documents')}
    >
      <div className="w-16 h-16 bg-brand-500 rounded-full flex items-center justify-center mb-4 shadow-lg shadow-brand-500/30">
        <UploadCloud className="w-8 h-8 text-white" />
      </div>
      <h3 className="text-lg font-bold text-slate-900 mb-2">Quick Upload</h3>
      <p className="text-sm text-slate-600">Drop your Bill of Lading, Invoice, or Packing List here for instant OCR.</p>
      
      <div className="mt-6 flex gap-2">
        <span className="px-3 py-1 bg-white rounded-full text-xs font-semibold text-slate-500 flex items-center gap-1 border border-slate-200">
          <FileText className="w-3 h-3" /> PDF
        </span>
        <span className="px-3 py-1 bg-white rounded-full text-xs font-semibold text-slate-500 flex items-center gap-1 border border-slate-200">
          <FileText className="w-3 h-3" /> JPG/PNG
        </span>
      </div>
    </motion.div>
  );
}
