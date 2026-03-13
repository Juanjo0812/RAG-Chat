import React from 'react';
import { useChatStore } from '../store/chatStore';

export default function Sidebar({ onOpenSettings, onOpenAddSources }) {
  const { chats, activeChat, createChat, setActiveChat, deleteChat, clearAllChats, sidebarOpen } = useChatStore();

  return (
    <aside 
      className={`flex-shrink-0 bg-[var(--bg-sidebar)] flex flex-col sidebar-transition ${sidebarOpen ? 'w-64' : 'w-0 overflow-hidden'}`}
    >
      {/* Brand */}
      <div className="p-5 pb-0 whitespace-nowrap">
        <div className="mb-6">
          <div className="flex items-center gap-2 mb-0.5">
            <span className="text-[22px] font-black text-white tracking-[-0.04em] select-none">◆ NEXUS</span>
          </div>
          <p className="text-[9px] font-semibold text-[var(--text-secondary)] uppercase tracking-[0.25em]">RAG Intelligence</p>
        </div>

        {/* New Chat Button */}
        <button 
          onClick={() => createChat()}
          className="w-full flex items-center justify-center gap-2 border border-white/40 hover:border-white hover:bg-white/5 text-white py-2.5 px-4 rounded-lg transition-all text-sm font-semibold mb-4 active:scale-[0.97]"
        >
          <span className="material-symbols-outlined text-lg">add</span>
          <span>New Chat</span>
        </button>

        {/* Add Sources */}
        <button 
          onClick={onOpenAddSources}
          className="w-full flex items-center gap-3 px-3 py-2 text-[var(--text-secondary)] hover:text-white hover:bg-[var(--hover-state)] rounded-lg transition-colors text-sm mb-1"
        >
          <span className="material-symbols-outlined text-lg">attach_file</span>
          <span>Add Sources</span>
        </button>
      </div>

      {/* Chat History */}
      <nav className="flex-1 overflow-y-auto px-3 pt-4 space-y-1 custom-scrollbar">
        <h3 className="px-3 mb-2 text-[10px] font-bold text-[var(--text-secondary)] uppercase tracking-widest whitespace-nowrap">Recent</h3>
        {chats.length === 0 ? (
          <p className="px-3 text-xs text-[var(--text-secondary)] whitespace-nowrap">No conversations yet.</p>
        ) : (
          chats.map(c => (
             <div 
               key={c.id}
               onClick={() => setActiveChat(c.id)}
               className={`chat-item cursor-pointer flex items-center gap-3 px-3 py-2 rounded-lg transition-colors text-sm group relative ${c.id === activeChat ? 'bg-[var(--hover-state)] text-white' : 'text-[var(--text-secondary)] hover:bg-[var(--hover-state)] hover:text-white'}`}
             >
               <span className="material-symbols-outlined text-lg flex-shrink-0">chat_bubble</span>
               <span className="truncate flex-1">{c.title}</span>
               <button 
                 onClick={(e) => { e.stopPropagation(); deleteChat(c.id); }}
                 className="chat-delete opacity-0 group-hover:opacity-100 p-0.5 hover:text-red-400 transition-all flex-shrink-0" 
                 title="Delete chat"
               >
                 <span className="material-symbols-outlined text-base">delete</span>
               </button>
             </div>
          ))
        )}
      </nav>

      {/* Bottom actions */}
      <div className="p-3 border-t border-[var(--border-color)] space-y-1 whitespace-nowrap">
        <button 
          onClick={clearAllChats}
          className="w-full flex items-center gap-3 px-3 py-2 text-[var(--text-secondary)] hover:text-red-400 hover:bg-red-400/5 rounded-lg transition-colors text-sm"
        >
          <span className="material-symbols-outlined text-lg">delete_sweep</span>
          <span>Clear All Chats</span>
        </button>
        <button 
          onClick={onOpenSettings}
          className="w-full flex items-center gap-3 px-3 py-2 text-[var(--text-secondary)] hover:text-white hover:bg-[var(--hover-state)] rounded-lg transition-colors text-sm"
        >
          <span className="material-symbols-outlined text-lg">settings</span>
          <span>Settings</span>
        </button>
      </div>
    </aside>
  );
}
