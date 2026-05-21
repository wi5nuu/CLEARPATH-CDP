import { CheckCircle, Settings, PlayCircle } from 'lucide-react';
import { declarationService } from '../../services/declarationService';

export default function DeclarationTable({ declarations, setDeclarations }: { declarations: any[], setDeclarations: any }) {

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'DRAFT': return 'bg-slate-100 text-slate-700 border-slate-200';
      case 'SUBMITTING': return 'bg-brand-100 text-brand-700 border-brand-200 animate-pulse';
      case 'APPROVED_GREEN': return 'bg-emerald-100 text-emerald-700 border-emerald-200';
      case 'REJECTED': return 'bg-rose-100 text-rose-700 border-rose-200';
      default: return 'bg-slate-100 text-slate-700 border-slate-200';
    }
  };

  const submitToCeisa = async (id: string) => {
    setDeclarations((prev: any[]) => prev.map(d => d.id === id ? { ...d, status: 'SUBMITTING' } : d));
    try {
      await declarationService.submitToCeisa(id);
    } catch (error) {
      console.error('CEISA Submission failed:', error);
      setDeclarations((prev: any[]) => prev.map(d => d.id === id ? { ...d, status: 'REJECTED' } : d));
    }
  };

  return (
    <div className="flex-1 overflow-y-auto p-4 space-y-4">
      {declarations.map((decl) => (
        <div key={decl.id} className="border border-slate-200 rounded-xl p-5 hover:border-brand-300 hover:shadow-md transition-all cursor-pointer group">
          <div className="flex items-start justify-between mb-4">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-brand-50 rounded-lg flex items-center justify-center">
                <span className="font-bold text-brand-600">CE</span>
              </div>
              <div>
                <h3 className="font-bold text-slate-900">{decl.aju}</h3>
                <p className="text-xs text-slate-500">{decl.docType} • Created {decl.date}</p>
              </div>
            </div>
            <span className={`px-3 py-1 rounded-full text-xs font-bold border ${getStatusBadge(decl.status)}`}>
              {decl.status.replace('_', ' ')}
            </span>
          </div>

          <div className="flex items-center justify-between pt-4 border-t border-slate-100">
            <div className="flex items-center gap-2 text-sm text-slate-600">
              {decl.responses.length > 0 ? (
                <span className="flex items-center gap-1 text-emerald-600">
                  <CheckCircle className="w-4 h-4" /> Latest: {decl.responses[0].desc}
                </span>
              ) : (
                <span className="text-slate-400">No responses yet</span>
              )}
            </div>
            
            <div className="flex items-center gap-2">
              <button className="p-2 text-slate-400 hover:bg-slate-100 hover:text-slate-700 rounded-lg transition-colors">
                <Settings className="w-5 h-5" />
              </button>
              {decl.status === 'DRAFT' && (
                <button 
                  onClick={(e) => { e.stopPropagation(); submitToCeisa(decl.id); }}
                  className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-brand-500 to-indigo-600 text-white rounded-lg hover:from-brand-600 hover:to-indigo-700 text-sm font-medium shadow-sm transition-all"
                >
                  <PlayCircle className="w-4 h-4" />
                  Submit CEISA
                </button>
              )}
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}
