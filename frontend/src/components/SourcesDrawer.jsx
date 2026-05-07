import React, { useState } from 'react';
import { useChatStore } from '../store/chatStore';
import { deleteDocument } from '../api/client';

function documentStatusTone(status) {
  if (status === 'ready') return 'border-green-400/25 text-green-300';
  if (status === 'processing') return 'border-blue-400/25 text-blue-300';
  if (status === 'failed') return 'border-red-400/25 text-red-300';
  return 'border-zinc-400/25 text-zinc-300';
}

function score(value) {
  return typeof value === 'number' ? value.toFixed(3) : '0.000';
}

export default function SourcesDrawer() {
  const {
    chats,
    activeChat,
    documents,
    currentRetrieval,
    settings,
    sourcesOpen,
    toggleSources,
    toggleDocumentSelection,
    setAllReadyDocumentsSelected,
    setDocuments,
  } = useChatStore();
  const [confirmId, setConfirmId] = useState(null);
  const [deleteError, setDeleteError] = useState(null);

  const currentChat = chats.find((chat) => chat.id === activeChat);
  const latestAssistantMessage = [...(currentChat?.messages || [])]
    .reverse()
    .find((message) => message.role === 'assistant' && (message.citations?.length || message.retrievalDebug?.length || message.standaloneQuery));

  const citations = latestAssistantMessage?.citations || currentRetrieval?.citations || [];
  const retrievalDebug = latestAssistantMessage?.retrievalDebug || currentRetrieval?.retrieval_debug || [];
  const supportLevel = latestAssistantMessage?.supportLevel || currentRetrieval?.support_level;
  const standaloneQuery = latestAssistantMessage?.standaloneQuery || currentRetrieval?.standalone_query;

  return (
    <aside className={`sources-drawer flex flex-shrink-0 flex-col overflow-hidden bg-[var(--bg-sidebar)] ${sourcesOpen ? 'w-[22rem]' : 'w-0'}`}>
      <div className="flex items-center justify-between whitespace-nowrap border-b border-[var(--border-color)] p-5">
        <div>
          <h3 className="flex items-center gap-2 text-xs font-bold uppercase tracking-widest text-white">
            <span className="material-symbols-outlined text-lg">library_books</span>
            Sources
          </h3>
          <p className="mt-1 text-[10px] text-[var(--text-secondary)]">Select documents and inspect grounded evidence.</p>
        </div>
        <button onClick={toggleSources} className="rounded p-1 text-[var(--text-secondary)] transition-colors hover:text-white">
          <span className="material-symbols-outlined text-lg">close</span>
        </button>
      </div>

      <div className="custom-scrollbar flex-1 space-y-5 overflow-y-auto p-4">
        <section>
          <div className="mb-3 flex items-center justify-between">
            <div className="text-[10px] font-bold uppercase tracking-widest text-[var(--text-secondary)]">Knowledge Base</div>
            <div className="flex gap-2 text-[10px] font-semibold uppercase tracking-widest text-[var(--text-secondary)]">
              <button onClick={() => setAllReadyDocumentsSelected(true)} className="transition-colors hover:text-white">All</button>
              <button onClick={() => setAllReadyDocumentsSelected(false)} className="transition-colors hover:text-white">None</button>
            </div>
          </div>
          {deleteError && (
            <div className="mb-3 rounded-xl border border-red-400/25 bg-red-400/10 p-3 text-xs text-red-300">
              {deleteError}
            </div>
          )}
          <div className="space-y-2">
            {documents.length === 0 ? (
              <div className="rounded-xl border border-dashed border-[var(--border-color)] p-4 text-xs text-[var(--text-secondary)]">
                No documents uploaded yet. Use "Add Sources" to create the knowledge base.
              </div>
            ) : (
              documents.map((document) => (
                <div
                  key={document.id}
                  className={`w-full rounded-xl border bg-[var(--bg-card)] p-3 text-left transition-colors ${
                    document.selected ? 'border-white/50' : 'border-[var(--border-color)]'
                  } ${document.status === 'ready' ? 'hover:border-white' : 'opacity-80'}`}
                >
                  <div className="mb-1 flex items-start justify-between gap-3">
                    <button
                      onClick={() => document.status === 'ready' && toggleDocumentSelection(document.id)}
                      className="min-w-0 flex-1 text-left"
                    >
                      <div className="truncate text-xs font-semibold text-white">{document.file_name}</div>
                      <div className="mt-1 text-[10px] text-[var(--text-secondary)]">
                        {document.chunk_count || 0} chunks
                      </div>
                    </button>
                    <div className="flex items-center gap-2">
                      <div className={`rounded-full border px-2 py-0.5 text-[10px] font-bold uppercase ${documentStatusTone(document.status)}`}>
                        {document.status}
                      </div>
                      {confirmId === document.id ? (
                        <div className="flex items-center gap-1">
                          <button
                            onClick={async () => {
                              try {
                                await deleteDocument(document.id);
                                setDocuments(documents.filter((d) => d.id !== document.id));
                                setDeleteError(null);
                              } catch (err) {
                                setDeleteError(err.message || 'Failed to delete document.');
                              }
                              setConfirmId(null);
                            }}
                            className="rounded bg-red-500/20 px-2 py-0.5 text-[10px] font-bold text-red-300 hover:bg-red-500/30"
                          >
                            Confirm
                          </button>
                          <button
                            onClick={() => setConfirmId(null)}
                            className="rounded bg-white/5 px-2 py-0.5 text-[10px] font-bold text-[var(--text-secondary)] hover:bg-white/10"
                          >
                            Cancel
                          </button>
                        </div>
                      ) : (
                        <button
                          onClick={() => {
                            setDeleteError(null);
                            setConfirmId(document.id);
                          }}
                          className="rounded p-1 text-[var(--text-secondary)] transition-colors hover:text-red-300"
                          title="Delete document"
                        >
                          <span className="material-symbols-outlined text-sm">delete</span>
                        </button>
                      )}
                    </div>
                  </div>
                  {document.last_error && (
                    <div className="mt-2 text-[10px] text-red-300">{document.last_error}</div>
                  )}
                </div>
              ))
            )}
          </div>
        </section>

        <section>
          <div className="mb-3 flex items-center justify-between">
            <div className="text-[10px] font-bold uppercase tracking-widest text-[var(--text-secondary)]">Evidence</div>
            {supportLevel && (
              <div className="rounded-full border border-white/10 bg-white/5 px-2 py-0.5 text-[10px] font-bold uppercase text-white">
                {supportLevel.replace('_', ' ')}
              </div>
            )}
          </div>

          {standaloneQuery && (
            <div className="mb-3 rounded-xl border border-[var(--border-color)] bg-[var(--bg-card)] p-3 text-xs text-[var(--text-secondary)]">
              <div className="mb-1 text-[10px] font-bold uppercase tracking-widest text-white">Standalone Query</div>
              <div>{standaloneQuery}</div>
            </div>
          )}

          {citations.length === 0 ? (
            <div className="rounded-xl border border-dashed border-[var(--border-color)] p-4 text-xs text-[var(--text-secondary)]">
              Ask a question to inspect retrieved snippets and citations.
            </div>
          ) : (
            <div className="space-y-3">
              {citations.map((citation) => (
                <div key={citation.chunk_id} className="rounded-xl border border-[var(--border-color)] bg-[var(--bg-card)] p-3">
                  <div className="mb-1 flex items-center justify-between gap-3">
                    <div className="truncate text-xs font-semibold text-white">
                      [{citation.source_number}] {citation.file_name}
                    </div>
                    <div className="text-[10px] text-[var(--text-secondary)]">
                      {citation.page ? `p. ${citation.page}` : 'n/a'}
                    </div>
                  </div>
                  <div className="text-xs leading-relaxed text-[var(--text-secondary)]">{citation.snippet}</div>
                </div>
              ))}
            </div>
          )}
        </section>

        {settings.showRetrievalDebug && retrievalDebug.length > 0 && (
          <section>
            <div className="mb-3 text-[10px] font-bold uppercase tracking-widest text-[var(--text-secondary)]">Retrieval Debug</div>
            <div className="space-y-2">
              {retrievalDebug.map((item) => (
                <div key={item.chunk_id} className="rounded-xl border border-[var(--border-color)] bg-[var(--bg-card)] p-3">
                  <div className="mb-2 truncate text-xs font-semibold text-white">{item.file_name}</div>
                  <div className="mb-2 flex flex-wrap gap-2 text-[10px] text-[var(--text-secondary)]">
                    {typeof item.prompt_id === 'number' && (
                      <span className="rounded-full border border-white/10 bg-white/5 px-2 py-0.5">
                        Prompt {String(item.prompt_id).padStart(2, '0')}
                      </span>
                    )}
                    {item.prompt_title && (
                      <span className="rounded-full border border-white/10 bg-white/5 px-2 py-0.5">
                        {item.prompt_title}
                      </span>
                    )}
                    {item.section_type && (
                      <span className="rounded-full border border-white/10 bg-white/5 px-2 py-0.5">
                        {item.section_type}
                      </span>
                    )}
                  </div>
                  <div className="grid grid-cols-2 gap-2 text-[10px] text-[var(--text-secondary)]">
                    <div>Lexical: {score(item.lexical_score)}</div>
                    <div>Vector: {score(item.vector_score)}</div>
                    <div>RRF: {score(item.rrf_score)}</div>
                    <div>Rerank: {score(item.rerank_score)}</div>
                  </div>
                  {item.snippet && (
                    <div className="mt-2 text-xs leading-relaxed text-[var(--text-secondary)]">{item.snippet}</div>
                  )}
                </div>
              ))}
            </div>
          </section>
        )}
      </div>
    </aside>
  );
}
