import { useState } from 'react';
import { UploadCloud, Loader2 } from 'lucide-react';
import { documentService } from '../../services/documentService';

export default function DropZone({ onUploadSuccess }: { onUploadSuccess: (doc: any) => void }) {
  const [dragActive, setDragActive] = useState(false);
  const [uploading, setUploading] = useState(false);

  const handleDrag = (e: any) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = async (e: any) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFiles(e.dataTransfer.files);
    }
  };

  const handleChange = (e: any) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      handleFiles(e.target.files);
    }
  };

  const handleFiles = async (files: any) => {
    setUploading(true);
    try {
      const doc = await documentService.upload(files[0]);
      onUploadSuccess(doc);
    } catch (error) {
      console.error('Upload failed:', error);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div 
      className={`relative border-2 border-dashed rounded-2xl p-12 flex flex-col items-center justify-center transition-all ${
        dragActive ? 'border-brand-500 bg-brand-50' : 'border-slate-300 bg-white hover:bg-slate-50'
      }`}
      onDragEnter={handleDrag}
      onDragLeave={handleDrag}
      onDragOver={handleDrag}
      onDrop={handleDrop}
    >
      <div className="w-20 h-20 bg-slate-100 rounded-full flex items-center justify-center mb-6">
        {uploading ? (
          <Loader2 className="w-10 h-10 text-brand-500 animate-spin" />
        ) : (
          <UploadCloud className="w-10 h-10 text-slate-400" />
        )}
      </div>
      
      <h3 className="text-xl font-bold text-slate-900 mb-2">
        Drag & Drop your files here
      </h3>
      <p className="text-slate-500 mb-8 text-center max-w-md">
        Supported formats: PDF, JPG, PNG, TIFF. Max file size: 10MB.<br/>
        Auto-classification enabled.
      </p>

      <label className="relative cursor-pointer bg-slate-900 hover:bg-slate-800 text-white font-medium py-3 px-6 rounded-lg transition-colors shadow-lg">
        <span>Browse Files</span>
        <input 
          type="file" 
          className="hidden" 
          onChange={handleChange} 
          multiple 
          accept=".pdf,.png,.jpg,.jpeg,.tiff" 
        />
      </label>
    </div>
  );
}
