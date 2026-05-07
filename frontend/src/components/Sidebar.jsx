import React from 'react';
import { useChatStore } from '../store/chatStore';

function statusLabel(apiStatus) {
  if (apiStatus === 'streaming') return 'Streaming';
  if (apiStatus === 'online') return 'Backend online';
  if (apiStatus === 'offline') return 'Backend offline';
  if (apiStatus === 'error') return 'Needs attention';
  return 'Idle';
}

function statusTone(apiStatus) {
  if (apiStatus === 'online') return 'bg-green-500/15 text-green-300 border-green-400/30';
  if (apiStatus === 'streaming') return 'bg-blue-500/15 text-blue-300 border-blue-400/30';
  if (apiStatus === 'error') return 'bg-amber-500/15 text-amber-300 border-amber-400/30';
  return 'bg-zinc-500/15 text-zinc-300 border-zinc-400/30';
}

export default function Sidebar({ onOpenSettings, onOpenAddSources }) {
  const {
    chats,
    activeChat,
    createChat,
    setActiveChat,
    deleteChat,
    clearAllChats,
    sidebarOpen,
    documents,
    apiStatus,
  } = useChatStore();

  const readyDocuments = documents.filter((document) => document.status === 'ready').length;
  const selectedDocuments = documents.filter((document) => document.status === 'ready' && document.selected).length;

  return (
    <aside className={`sidebar-transition flex flex-shrink-0 flex-col bg-[var(--bg-sidebar)] ${sidebarOpen ? 'w-72' : 'w-0 overflow-hidden'}`}>
      <div className="whitespace-nowrap p-5 pb-3">
        <div className="mb-5">
          <div className="flex items-center gap-2 mb-0.5">
            <img src="/logo.png" alt="NEXUS Logo" className="w-6 h-6 object-cover rounded-md" />
            <span className="text-[22px] font-black text-white tracking-[-0.04em] select-none">NEXUS</span>
          </div>
          <p className="text-[9px] font-semibold uppercase tracking-[0.25em] text-[var(--text-secondary)]">Grounded RAG Chat</p>
        </div>

        <div className={`mb-4 rounded-xl border px-3 py-2 text-[11px] font-semibold ${statusTone(apiStatus)}`}>
          <div>{statusLabel(apiStatus)}</div>
          <div className="mt-1 text-[10px] font-medium text-inherit/80">
            {selectedDocuments} selected / {readyDocuments} ready
          </div>
        </div>

        <button
          onClick={() => createChat()}
          className="mb-3 flex w-full items-center justify-center gap-2 rounded-lg border border-white/40 px-4 py-2.5 text-sm font-semibold text-white transition-all hover:border-white hover:bg-white/5 active:scale-[0.97]"
        >
          <span className="material-symbols-outlined text-lg">add</span>
          <span>New Chat</span>
        </button>

        <button
          onClick={onOpenAddSources}
          className="mb-1 flex w-full items-center gap-3 rounded-lg px-3 py-2 text-sm text-[var(--text-secondary)] transition-colors hover:bg-[var(--hover-state)] hover:text-white"
        >
          <span className="material-symbols-outlined text-lg">attach_file</span>
          <span>Add Sources</span>
        </button>
      </div>

      <nav className="custom-scrollbar flex-1 space-y-1 overflow-y-auto px-3 pt-3">
        <div className="mb-2 px-3 text-[10px] font-bold uppercase tracking-widest text-[var(--text-secondary)]">Recent</div>
        {chats.length === 0 ? (
          <p className="px-3 text-xs text-[var(--text-secondary)]">No conversations yet.</p>
        ) : (
          chats.map((chat) => (
            <div
              key={chat.id}
              onClick={() => setActiveChat(chat.id)}
              className={`group relative flex cursor-pointer items-center gap-3 rounded-lg px-3 py-2 text-sm transition-colors ${
                chat.id === activeChat
                  ? 'bg-[var(--hover-state)] text-white'
                  : 'text-[var(--text-secondary)] hover:bg-[var(--hover-state)] hover:text-white'
              }`}
            >
              <span className="material-symbols-outlined flex-shrink-0 text-lg">chat_bubble</span>
              <span className="flex-1 truncate">{chat.title}</span>
              <button
                onClick={(event) => {
                  event.stopPropagation();
                  deleteChat(chat.id);
                }}
                className="chat-delete flex-shrink-0 p-0.5 opacity-0 transition-all hover:text-red-400 group-hover:opacity-100"
                title="Delete chat"
              >
                <span className="material-symbols-outlined text-base">delete</span>
              </button>
            </div>
          ))
        )}
      </nav>

      <div className="space-y-1 border-t border-[var(--border-color)] p-3 whitespace-nowrap">
        <button
          onClick={clearAllChats}
          className="flex w-full items-center gap-3 rounded-lg px-3 py-2 text-sm text-[var(--text-secondary)] transition-colors hover:bg-red-400/5 hover:text-red-400"
        >
          <span className="material-symbols-outlined text-lg">delete_sweep</span>
          <span>Clear Chats</span>
        </button>
        <button
          onClick={onOpenSettings}
          className="flex w-full items-center gap-3 rounded-lg px-3 py-2 text-sm text-[var(--text-secondary)] transition-colors hover:bg-[var(--hover-state)] hover:text-white"
        >
          <span className="material-symbols-outlined text-lg">settings</span>
          <span>Settings</span>
        </button>
      </div>
    </aside>
  );
}
