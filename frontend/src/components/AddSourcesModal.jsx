import React, { useState, useRef } from 'react';
import { useChatStore } from '../store/chatStore';

export default function AddSourcesModal({ onClose }) {
  const [files, setFiles] = useState([]);
  const fileInputRef = useRef(null);
  const { addSources } = useChatStore();

  const handleFileChange = (e) => {
    if (e.target.files) {
      setFiles(prev => [...prev, ...Array.from(e.target.files)]);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    if (e.dataTransfer.files) {
      setFiles(prev => [...prev, ...Array.from(e.dataTransfer.files)]);
    }
  };

  const removeFile = (index) => {
    setFiles(files.filter((_, i) => i !== index));
  };

  const handleUpload = () => {
    // Mock upload indexing
    addSources(files.map(f => f.name));
    onClose();
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center modal-overlay" onClick={onClose}>
      <div className="bg-[var(--bg-card)] border border-[var(--border-color)] rounded-2xl w-full max-w-md mx-4 shadow-2xl" onClick={e => e.stopPropagation()}>
        <div className="flex items-center justify-between p-5 border-b border-[var(--border-color)]">
          <h2 className="text-sm font-bold text-white">Add Sources</h2>
          <button onClick={onClose} className="p-1 text-[var(--text-secondary)] hover:text-white rounded transition-colors">
            <span className="material-symbols-outlined text-lg">close</span>
          </button>
        </div>
        
        <div className="p-5">
          <div 
            onDragOver={e => e.preventDefault()}
            onDrop={handleDrop}
            onClick={() => fileInputRef.current?.click()}
            className="border-2 border-dashed border-[var(--border-color)] rounded-xl p-10 text-center hover:border-[var(--text-secondary)] transition-colors cursor-pointer"
          >
            <span className="material-symbols-outlined text-3xl text-[var(--text-secondary)] mb-3 block">cloud_upload</span>
            <p className="text-sm text-white font-medium mb-1">Drop files here or click to browse</p>
            <p className="text-[10px] text-[var(--text-secondary)]">Supports PDF, TXT, MD, DOCX — Max 10MB per file</p>
            <input 
              ref={fileInputRef}
              type="file" 
              multiple 
              accept=".pdf,.txt,.md,.docx" 
              className="hidden" 
              onChange={handleFileChange}
            />
          </div>

          <div className="mt-4 space-y-2 max-h-40 overflow-y-auto custom-scrollbar">
            {files.map((f, i) => (
              <div key={i} className="flex items-center justify-between bg-[var(--bg-main)] border border-[var(--border-color)] rounded-lg px-3 py-2">
                <div className="flex items-center gap-2 min-w-0">
                  <span className="material-symbols-outlined text-sm text-[var(--text-secondary)]">description</span>
                  <span className="text-xs text-white truncate">{f.name}</span>
                  <span className="text-[10px] text-[var(--text-secondary)]">{(f.size / 1024).toFixed(1)}KB</span>
                </div>
                <button onClick={() => removeFile(i)} className="text-[var(--text-secondary)] hover:text-red-400 transition-colors">
                  <span className="material-symbols-outlined text-base">close</span>
                </button>
              </div>
            ))}
          </div>
        </div>

        <div className="p-5 border-t border-[var(--border-color)] flex justify-end gap-3">
          <button onClick={onClose} className="px-4 py-2 text-xs text-[var(--text-secondary)] hover:text-white transition-colors">Cancel</button>
          <button 
            onClick={handleUpload}
            disabled={files.length === 0}
            className="px-5 py-2 bg-white text-black text-xs font-bold rounded-lg hover:bg-[#D0D0D0] transition-colors active:scale-95 disabled:opacity-30"
          >
            Upload & Index
          </button>
        </div>
      </div>
    </div>
  );
}
