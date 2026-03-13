import React from 'react';
import { useChatStore } from '../store/chatStore';

export default function SourcesDrawer() {
  const { sources, sourcesOpen, toggleSources } = useChatStore();

  return (
    <aside 
      className={`flex-shrink-0 bg-[var(--bg-sidebar)] flex flex-col overflow-hidden sources-drawer ${sourcesOpen ? 'w-72' : 'w-0'}`}
    >
      <div className="p-5 border-b border-[var(--border-color)] flex items-center justify-between whitespace-nowrap">
        <h3 className="text-xs font-bold text-white uppercase tracking-widest flex items-center gap-2">
          <span className="material-symbols-outlined text-lg">library_books</span>
          Sources
        </h3>
        <button onClick={toggleSources} className="p-1 text-[var(--text-secondary)] hover:text-white rounded transition-colors">
          <span className="material-symbols-outlined text-lg">close</span>
        </button>
      </div>
      
      <div className="flex-1 overflow-y-auto p-4 space-y-3 custom-scrollbar">
        {sources.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-center py-12 whitespace-nowrap">
            <span className="material-symbols-outlined text-3xl text-[var(--border-color)] mb-3">folder_open</span>
            <p className="text-xs text-[var(--text-secondary)]">No sources loaded yet.<br/>Use "Add Sources" to upload documents.</p>
          </div>
        ) : (
          sources.map((s, i) => {
            const icon = s.endsWith('.pdf') ? 'picture_as_pdf' : s.endsWith('.xlsx') ? 'table_chart' : 'description';
            return (
              <div key={i} className="p-3 bg-[var(--bg-card)] border border-[var(--border-color)] rounded-xl group cursor-pointer hover:border-[var(--text-secondary)] transition-colors">
                <div className="flex items-center gap-3 mb-1">
                  <span className="material-symbols-outlined text-[var(--text-secondary)]">{icon}</span>
                  <span className="text-xs font-medium truncate text-white">{s}</span>
                </div>
                <div className="text-[10px] text-[var(--text-secondary)] leading-relaxed">Referenced in conversation</div>
              </div>
            );
          })
        )}
      </div>
    </aside>
  );
}
