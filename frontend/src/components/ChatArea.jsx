import React, { useEffect, useRef, useState } from 'react';
import { MODEL_OPTIONS, useChatStore } from '../store/chatStore';
import { useChatStream } from '../hooks/useChatStream';
import SplineBackground from './SplineBackground';

function modelLabel(modelId) {
  return MODEL_OPTIONS.find((option) => option.id === modelId)?.label || modelId;
}

function supportTone(level) {
  if (level === 'supported') return 'border-green-400/25 bg-green-500/10 text-green-300';
  if (level === 'partial') return 'border-amber-400/25 bg-amber-500/10 text-amber-300';
  if (level === 'not_supported') return 'border-zinc-400/25 bg-zinc-500/10 text-zinc-300';
  return 'border-white/10 bg-white/5 text-white';
}

export default function ChatArea({ onOpenAddSources }) {
  const {
    chats,
    activeChat,
    toggleSidebar,
    toggleSources,
    selectedModel,
    setModel,
    settings,
    documents,
    apiStatus,
  } = useChatStore();
  const [chatError, setChatError] = useState('');
  const { sendMessage, stopGeneration, regenerate, isStreaming } = useChatStream({
    onChatError: setChatError,
  });

  const [inputVal, setInputVal] = useState('');
  const [modelDropdownOpen, setModelDropdownOpen] = useState(false);

  const scrollContainerRef = useRef(null);

  const currentChat = chats.find((chat) => chat.id === activeChat);
  const messages = currentChat?.messages || [];
  const selectedDocuments = documents.filter((document) => document.selected && document.status === 'ready');
  const lastAssistantMessageId = [...messages].reverse().find((m) => m.role === 'assistant')?.id;

  useEffect(() => {
    const el = scrollContainerRef.current;
    if (el) el.scrollTo({ top: el.scrollHeight, behavior: 'smooth' });
  }, [messages, isStreaming]);

  async function handleSend() {
    if (!inputVal.trim() || isStreaming) return;
    setChatError('');
    const message = inputVal;
    setInputVal('');
    try {
      await sendMessage(message);
    } catch {
      setInputVal(message);
    }
  }

  function handleKeyDown(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      handleSend();
    }
  }

  function copyText(text) {
    navigator.clipboard.writeText(text);
  }

  function exportChat() {
    if (!currentChat || currentChat.messages.length === 0) return;
    const text = currentChat.messages
      .map((message) => `[${message.role.toUpperCase()}]\n${message.content}\n`)
      .join('\n---\n\n');
    const blob = new Blob([text], { type: 'text/plain' });
    const anchor = document.createElement('a');
    anchor.href = URL.createObjectURL(blob);
    anchor.download = `nexus-chat-${currentChat.title.replace(/[^a-z0-9]/gi, '_')}.txt`;
    anchor.click();
  }

  return (
    <>
      <header className="relative z-10 flex h-14 flex-shrink-0 items-center justify-between border-b border-[var(--border-color)] bg-[var(--bg-main)] px-5">
        <div className="flex items-center gap-3">
          <button onClick={toggleSidebar} className="rounded-lg p-1.5 text-[var(--text-secondary)] transition-colors hover:bg-[var(--hover-state)] hover:text-white">
            <span className="material-symbols-outlined text-xl">menu</span>
          </button>

          <div className="relative">
            <button
              onClick={() => setModelDropdownOpen((open) => !open)}
              className="flex items-center gap-2 rounded-lg border border-[var(--border-color)] bg-[var(--bg-card)] px-3 py-1.5 text-xs font-bold text-white transition-colors hover:bg-[var(--hover-state)]"
            >
              <span className={`h-2 w-2 rounded-full ${apiStatus === 'online' || apiStatus === 'streaming' ? 'bg-green-400' : 'bg-amber-400'}`}></span>
              <span>{modelLabel(selectedModel)}</span>
              <span className="material-symbols-outlined text-sm">expand_more</span>
            </button>

            {modelDropdownOpen && (
              <>
                <div className="fixed inset-0 z-40" onClick={() => setModelDropdownOpen(false)}></div>
                <div className="absolute left-0 top-10 z-50 w-72 overflow-hidden rounded-xl border border-[var(--border-color)] bg-[var(--bg-card)] shadow-2xl">
                  <div className="space-y-0.5 p-2">
                    {MODEL_OPTIONS.map((option) => (
                      <button
                        key={option.id}
                        onClick={() => {
                          setModel(option.id);
                          setModelDropdownOpen(false);
                        }}
                        className="flex w-full items-center justify-between rounded-lg px-3 py-2 text-left text-xs text-[var(--text-primary)] transition-colors hover:bg-[var(--hover-state)]"
                      >
                        <div>
                          <div className="font-semibold">{option.label}</div>
                          <div className="text-[10px] text-[var(--text-secondary)]">{option.note}</div>
                        </div>
                        {selectedModel === option.id && <span className="material-symbols-outlined text-base text-green-400">check_circle</span>}
                      </button>
                    ))}
                  </div>
                </div>
              </>
            )}
          </div>

          <div className="hidden rounded-full border border-white/10 bg-white/5 px-2.5 py-1 text-[10px] font-bold uppercase tracking-widest text-[var(--text-secondary)] md:block">
            {selectedDocuments.length} docs selected
          </div>
        </div>

        <div className="flex items-center gap-1">
          {isStreaming && (
            <button
              onClick={stopGeneration}
              className="rounded-lg border border-red-400/50 bg-red-500/10 p-2 text-red-400 transition-colors hover:bg-red-500/20"
              title="Stop generation"
            >
              <span className="material-symbols-outlined text-xl">stop</span>
            </button>
          )}
          <button onClick={toggleSources} className="rounded-lg p-2 text-[var(--text-secondary)] transition-colors hover:bg-[var(--hover-state)] hover:text-white" title="Toggle Sources">
            <span className="material-symbols-outlined text-xl">library_books</span>
          </button>
          <button onClick={exportChat} className="rounded-lg p-2 text-[var(--text-secondary)] transition-colors hover:bg-[var(--hover-state)] hover:text-white" title="Export Chat">
            <span className="material-symbols-outlined text-xl">download</span>
          </button>
        </div>
      </header>

      {/* 3D Robot — absolute within <main>, stays fixed regardless of chat state */}
      <SplineBackground />

      {/* Scrollable content — fade mask applied only when messages exist */}
      <div ref={scrollContainerRef} className={`custom-scrollbar chat-content-layer flex-1 overflow-y-auto ${messages.length > 0 ? 'chat-messages-fade' : ''}`}>
        {messages.length === 0 ? (
          <div className="flex h-full flex-col items-center justify-center px-6 pt-32 text-center">
            <h1 className="mb-2 text-2xl font-bold text-white">Welcome to NEXUS</h1>
            <p className="mb-8 max-w-md text-sm text-gray-300">
              Upload documents, index chunks, then ask grounded questions with citations and retrieval evidence.
            </p>
            <div className="grid w-full max-w-lg grid-cols-2 gap-3">
              {[
                { icon: 'search', title: 'Summarize selected docs', doc: 'Generate a grounded overview' },
                { icon: 'compare_arrows', title: 'Compare the selected documents', doc: 'Highlight differences and overlaps' },
                { icon: 'quiz', title: 'What evidence supports this claim?', doc: 'Ask for auditable snippets' },
                { icon: 'insights', title: 'Extract the main findings', doc: 'Focus on key sections' },
              ].map((suggestion) => (
                <button
                  key={suggestion.title}
                  onClick={() => setInputVal(suggestion.title)}
                  className="rounded-xl border border-[var(--border-color)] bg-[var(--bg-card)] p-4 text-left text-sm transition-colors hover:border-[var(--text-secondary)]"
                >
                  <span className="material-symbols-outlined mb-2 block text-lg text-[var(--text-secondary)]">{suggestion.icon}</span>
                  <span className="font-medium text-white">{suggestion.title}</span>
                  <span className="mt-1 block text-xs text-[var(--text-secondary)]">{suggestion.doc}</span>
                </button>
              ))}
            </div>
          </div>
        ) : (
          <div className="mx-auto w-full max-w-3xl space-y-6 px-4 py-20">
            {messages.map((message) => (
              message.role === 'user' ? (
                <div key={message.id} className="flex flex-row-reverse items-start gap-4">
                  <div className="flex h-8 w-8 flex-shrink-0 items-center justify-center overflow-hidden rounded-lg border border-[var(--border-color)] bg-[var(--hover-state)]">
                    <img src="/user.png" alt="User Avatar" className="h-full w-full object-cover" />
                  </div>
                  <div className="max-w-[80%]">
                    <div className="whitespace-pre-wrap rounded-2xl border border-[var(--border-color)] bg-[var(--hover-state)] p-4 text-sm text-white">
                      {message.content}
                    </div>
                  </div>
                </div>
              ) : (
                <div key={message.id} className="group flex items-start gap-4">
                  <div className="flex h-8 w-8 flex-shrink-0 items-center justify-center overflow-hidden rounded border border-[var(--border-color)] bg-[var(--bg-card)]">
                    <img src="/logo.png" alt="Bot Logo" className="h-full w-full object-cover" />
                  </div>
                  <div className="flex-1 space-y-3">
                    <div className={`rounded-2xl border p-5 text-sm leading-relaxed text-[var(--text-primary)] ${message.error ? 'border-red-400/25 bg-red-500/5' : 'border-[var(--border-color)] bg-[var(--bg-card)]'}`}>
                      {message.supportLevel && (
                        <div className={`mb-3 inline-flex rounded-full border px-2.5 py-1 text-[10px] font-bold uppercase tracking-widest ${supportTone(message.supportLevel)}`}>
                          {message.supportLevel.replace('_', ' ')}
                        </div>
                      )}

                      <p className={`whitespace-pre-wrap ${message.error ? 'text-red-300' : ''}`}>{message.content || (message.streaming ? 'Thinking...' : '')}</p>

                      {message.citations?.length > 0 && (
                        <div className="mt-4 space-y-2">
                          {message.citations.map((citation) => (
                            <div key={citation.chunk_id} className="rounded-xl border border-[var(--border-color)] bg-[var(--bg-main)] p-3">
                              <div className="mb-1 flex items-center justify-between gap-3">
                                <div className="truncate text-[11px] font-bold uppercase tracking-widest text-white">
                                  [{citation.source_number}] {citation.file_name}
                                </div>
                                <div className="text-[10px] text-[var(--text-secondary)]">
                                  {citation.page ? `p. ${citation.page}` : 'n/a'}
                                </div>
                              </div>
                              <div className="text-xs text-[var(--text-secondary)]">{citation.snippet}</div>
                            </div>
                          ))}
                        </div>
                      )}

                      <div className="mt-4 flex items-center gap-3 border-t border-[var(--border-color)] pt-3">
                        <button onClick={() => copyText(message.content)} className="flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-widest text-[var(--text-secondary)] transition-colors hover:text-white">
                          <span className="material-symbols-outlined text-sm">content_copy</span>
                          Copy
                        </button>
                        {message.id === lastAssistantMessageId && !isStreaming && (
                          <button onClick={() => { setChatError(''); regenerate(); }} className="flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-widest text-[var(--text-secondary)] transition-colors hover:text-white">
                            <span className="material-symbols-outlined text-sm">refresh</span>
                            Regenerate
                          </button>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              )
            ))}

            {isStreaming && (
              <div className="flex items-start gap-4">
                <div className="flex h-8 w-8 flex-shrink-0 items-center justify-center overflow-hidden rounded border border-[var(--border-color)] bg-[var(--bg-card)]">
                  <img src="/logo.png" alt="Bot Logo" className="h-full w-full object-cover" />
                </div>
                <div className="rounded-2xl border border-[var(--border-color)] bg-[var(--bg-card)] p-5">
                  <div className="dot-pulse flex gap-1.5">
                    <span className="h-2 w-2 rounded-full bg-[var(--text-secondary)]"></span>
                    <span className="h-2 w-2 rounded-full bg-[var(--text-secondary)]"></span>
                    <span className="h-2 w-2 rounded-full bg-[var(--text-secondary)]"></span>
                  </div>
                </div>
              </div>
            )}

          </div>
        )}
      </div>

      <div className="chat-content-layer p-4 pt-2">
        <div className="mx-auto max-w-3xl">
          {chatError && (
            <div className="mb-2 rounded-lg border border-red-400/25 bg-red-500/10 px-3 py-2 text-xs text-red-300">
              {chatError}
            </div>
          )}
          <div className="flex flex-col rounded-2xl border border-[var(--border-color)] bg-[var(--bg-card)] p-2 transition-all focus-within:border-[var(--text-secondary)]">
            <textarea
              value={inputVal}
              onChange={(event) => setInputVal(event.target.value)}
              onKeyDown={handleKeyDown}
              className="custom-scrollbar min-h-[52px] w-full resize-none border-none bg-transparent px-4 py-3 text-sm text-[var(--text-primary)] placeholder-[var(--text-secondary)] focus:ring-0"
              placeholder="Ask NEXUS about your indexed documents..."
              rows={1}
            />
            <div className="mt-auto flex items-center justify-between px-3 pb-1 pt-0.5">
              <div className="text-[10px] text-[var(--text-secondary)]">
                {Math.ceil(inputVal.length / 4)} / {settings.maxTokens} tokens
              </div>
              <div className="flex items-center gap-2">
                <button onClick={onOpenAddSources} className="rounded-lg p-1.5 text-[var(--text-secondary)] transition-colors hover:bg-[var(--hover-state)] hover:text-white" title="Attach file">
                  <span className="material-symbols-outlined text-xl">add_circle</span>
                </button>
                {isStreaming ? (
                  <button
                    onClick={stopGeneration}
                    className="rounded-lg border border-red-400/50 bg-red-500/10 p-1.5 text-red-400 transition-colors hover:bg-red-500/20"
                    title="Stop generation"
                  >
                    <span className="material-symbols-outlined text-xl font-bold">stop</span>
                  </button>
                ) : (
                  <button
                    onClick={handleSend}
                    disabled={!inputVal.trim()}
                    className="rounded-lg bg-white p-1.5 text-black transition-colors hover:bg-[#D0D0D0] active:scale-95 disabled:cursor-not-allowed disabled:opacity-30"
                  >
                    <span className="material-symbols-outlined text-xl font-bold">arrow_upward</span>
                  </button>
                )}
              </div>
            </div>
          </div>

          <div className="mt-2 flex flex-wrap items-center justify-between gap-2 text-[10px] text-[var(--text-secondary)]">
            <div>
              {selectedDocuments.length > 0
                ? `${selectedDocuments.length} indexed documents selected for retrieval`
                : 'Select ready documents from the Sources panel before asking a question.'}
            </div>
            <div>{chatError ? '' : 'Answers are grounded in retrieved snippets and may still need verification.'}</div>
          </div>
        </div>
      </div>
    </>
  );
}
