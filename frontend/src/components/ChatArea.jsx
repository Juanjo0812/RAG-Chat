import React, { useState, useRef, useEffect } from 'react';
import { useChatStore } from '../store/chatStore';

export default function ChatArea({ onOpenAddSources }) {
  const { 
    chats, activeChat, createChat, addMessage, addSources,
    toggleSidebar, toggleSources, 
    selectedModel, setModel, settings
  } = useChatStore();

  const [inputVal, setInputVal] = useState('');
  const [modelDropdownOpen, setModelDropdownOpen] = useState(false);
  const [isSimulating, setIsSimulating] = useState(false);
  
  const messagesEndRef = useRef(null);
  const textareaRef = useRef(null);

  const currentChat = chats.find(c => c.id === activeChat);
  const messages = currentChat?.messages || [];

  // Scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isSimulating]);

  const handleSend = () => {
    if (!inputVal.trim()) return;
    
    let chatId = activeChat;
    if (!chatId) {
       chatId = createChat(inputVal.slice(0, 40) + (inputVal.length > 40 ? '…' : ''));
    }
    
    addMessage(chatId, 'user', inputVal);
    const userMsg = inputVal;
    setInputVal('');
    
    // Simulate thinking
    setIsSimulating(true);
    setTimeout(() => {
      setIsSimulating(false);
      const responses = [
        { content: `Based on the available sources, here's what I found regarding "${userMsg}". The documents indicate relevant information that supports this query. Please note that this is a demo response — connect the backend API for real RAG-powered answers.`, sources: ['Document_1.pdf', 'Notes_v2.md'] },
        { content: `I've analyzed the indexed documents for your query. The key findings suggest multiple relevant sections across your knowledge base. Full RAG pipeline integration will enable precise, cited responses.`, sources: ['Report_2024.pdf'] },
        { content: `Your question touches on several areas covered in the uploaded sources. Once the backend RAG pipeline is active, I'll provide exact citations with page references.`, sources: ['Data_Analysis.xlsx', 'Summary.txt'] },
      ];
      const resp = responses[Math.floor(Math.random() * responses.length)];
      addMessage(chatId, 'assistant', resp.content, resp.sources);
      if (resp.sources) {
        addSources(resp.sources);
      }
    }, 1500 + Math.random() * 1000);
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const copyText = (text) => {
    navigator.clipboard.writeText(text);
  };

  const exportChat = () => {
    if (!currentChat || currentChat.messages.length === 0) return;
    const text = currentChat.messages.map(m => `[${m.role.toUpperCase()}]\n${m.content}\n`).join('\n---\n\n');
    const blob = new Blob([text], { type: 'text/plain' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `nexus-chat-${currentChat.title.replace(/[^a-z0-9]/gi, '_')}.txt`;
    a.click();
  };

  return (
    <>
      {/* Header */}
      <header className="h-14 flex-shrink-0 flex items-center justify-between px-5 border-b border-[var(--border-color)]">
        <div className="flex items-center gap-3">
          <button onClick={toggleSidebar} className="p-1.5 text-[var(--text-secondary)] hover:text-white hover:bg-[var(--hover-state)] rounded-lg transition-colors">
            <span className="material-symbols-outlined text-xl">menu</span>
          </button>

          {/* Model Selector */}
          <div className="relative">
            <button 
              onClick={() => setModelDropdownOpen(!modelDropdownOpen)}
              className="flex items-center gap-2 text-xs font-bold text-white hover:bg-[var(--hover-state)] px-3 py-1.5 rounded-lg border border-[var(--border-color)] transition-colors bg-[var(--bg-card)]"
            >
              <span className="w-2 h-2 rounded-full bg-green-400"></span>
              <span>{selectedModel}</span>
              <span className="material-symbols-outlined text-sm">expand_more</span>
            </button>
            
            {modelDropdownOpen && (
              <>
                <div className="fixed inset-0 z-40" onClick={() => setModelDropdownOpen(false)}></div>
                <div className="absolute top-10 left-0 w-60 bg-[var(--bg-card)] border border-[var(--border-color)] rounded-xl shadow-2xl z-50 overflow-hidden">
                  <div className="p-2 space-y-0.5">
                    {['Groq — Llama 3', 'OpenRouter — Mistral', 'OpenRouter — Gemma 2'].map(m => (
                      <button 
                        key={m}
                        onClick={() => { setModel(m); setModelDropdownOpen(false); }}
                        className="w-full text-left px-3 py-2 text-xs rounded-lg hover:bg-[var(--hover-state)] text-[var(--text-primary)] transition-colors flex items-center justify-between"
                      >
                        <div>
                          <div className="font-semibold">{m}</div>
                          <div className="text-[10px] text-[var(--text-secondary)]">Free Option</div>
                        </div>
                        {selectedModel === m && <span className="material-symbols-outlined text-green-400 text-base">check_circle</span>}
                      </button>
                    ))}
                  </div>
                </div>
              </>
            )}
          </div>
        </div>

        <div className="flex items-center gap-1">
          <button onClick={toggleSources} className="p-2 text-[var(--text-secondary)] hover:text-white hover:bg-[var(--hover-state)] rounded-lg transition-colors" title="Toggle Sources">
            <span className="material-symbols-outlined text-xl">library_books</span>
          </button>
          <button onClick={exportChat} className="p-2 text-[var(--text-secondary)] hover:text-white hover:bg-[var(--hover-state)] rounded-lg transition-colors" title="Export Chat">
            <span className="material-symbols-outlined text-xl">download</span>
          </button>
        </div>
      </header>

      {/* Chat Messages */}
      <div className="flex-1 overflow-y-auto custom-scrollbar">
        {messages.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-center px-6">
            <div className="mb-6"><span className="text-5xl font-black tracking-[-0.06em] text-white select-none">◆</span></div>
            <h1 className="text-2xl font-bold text-white mb-2">Welcome to NEXUS</h1>
            <p className="text-sm text-[var(--text-secondary)] max-w-md mb-8">Ask anything about your documents. NEXUS uses Retrieval-Augmented Generation to provide accurate, cited answers.</p>
            <div className="grid grid-cols-2 gap-3 max-w-lg w-full">
              {[
                { icon:'search', title:'Summarize my documents', doc:'Get a comprehensive overview' },
                { icon:'trending_up', title:'Find key insights', doc:'Extract important data points' },
                { icon:'compare_arrows', title:'Compare sections', doc:'Analyze differences across sources' },
                { icon:'quiz', title:'Ask a question', doc:'Query your knowledge base' }
              ].map((s, i) => (
                <button 
                  key={i} 
                  onClick={() => setInputVal(s.title)}
                  className="text-left p-4 rounded-xl border border-[var(--border-color)] bg-[var(--bg-card)] hover:border-[var(--text-secondary)] transition-colors text-sm"
                >
                  <span className="material-symbols-outlined text-[var(--text-secondary)] text-lg mb-2 block">{s.icon}</span>
                  <span className="text-white font-medium">{s.title}</span>
                  <span className="text-[var(--text-secondary)] text-xs block mt-1">{s.doc}</span>
                </button>
              ))}
            </div>
          </div>
        ) : (
          <div className="max-w-3xl mx-auto py-8 px-6 space-y-6">
            {messages.map((msg, i) => (
              msg.role === 'user' ? (
                <div key={i} className="flex items-start gap-4 flex-row-reverse">
                  <div className="w-8 h-8 rounded-lg bg-[var(--hover-state)] border border-[var(--border-color)] flex items-center justify-center flex-shrink-0">
                    <span className="material-symbols-outlined text-lg text-white">person</span>
                  </div>
                  <div className="max-w-[80%]">
                      <div className="bg-[var(--hover-state)] p-4 rounded-2xl text-sm border border-[var(--border-color)] text-white whitespace-pre-wrap">{msg.content}</div>
                  </div>
                </div>
              ) : (
                <div key={i} className="flex items-start gap-4 group">
                  <div className="w-8 h-8 rounded border border-[var(--border-color)] flex items-center justify-center bg-[var(--bg-card)] flex-shrink-0">
                      <span className="material-symbols-outlined text-lg text-white">bolt</span>
                  </div>
                  <div className="flex-1 space-y-3">
                    <div className="bg-[var(--bg-card)] border border-[var(--border-color)] p-5 rounded-2xl text-sm leading-relaxed text-[var(--text-primary)]">
                        <p className="whitespace-pre-wrap">{msg.content}</p>
                        {msg.sources && msg.sources.length > 0 && (
                          <div className="flex flex-wrap gap-2 mt-4">
                            {msg.sources.map((s, j) => (
                              <button key={j} className="flex items-center gap-1.5 px-2.5 py-1 bg-[var(--bg-main)] border border-[var(--border-color)] rounded-full text-[10px] font-bold text-[var(--text-secondary)] hover:border-white hover:text-white transition-colors uppercase tracking-tight">
                                <span className="material-symbols-outlined text-[12px]">description</span>Source {j+1}: {s}
                              </button>
                            ))}
                          </div>
                        )}
                        <div className="flex items-center gap-3 pt-3 mt-3 border-t border-[var(--border-color)]">
                            <button onClick={() => copyText(msg.content)} className="flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-widest text-[var(--text-secondary)] hover:text-white transition-colors">
                                <span className="material-symbols-outlined text-sm">content_copy</span> Copy
                            </button>
                        </div>
                    </div>
                  </div>
                </div>
              )
            ))}
            
            {isSimulating && (
              <div className="flex items-start gap-4">
                <div className="w-8 h-8 rounded border border-[var(--border-color)] flex items-center justify-center bg-[var(--bg-card)] flex-shrink-0">
                    <span className="material-symbols-outlined text-lg text-white">bolt</span>
                </div>
                <div className="bg-[var(--bg-card)] border border-[var(--border-color)] p-5 rounded-2xl">
                    <div className="dot-pulse flex gap-1.5">
                        <span className="w-2 h-2 rounded-full bg-[var(--text-secondary)]"></span>
                        <span className="w-2 h-2 rounded-full bg-[var(--text-secondary)]"></span>
                        <span className="w-2 h-2 rounded-full bg-[var(--text-secondary)]"></span>
                    </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>
        )}
      </div>

      {/* Input Area */}
      <div className="p-4 pt-2">
        <div className="max-w-3xl mx-auto">
          <div className="relative bg-[var(--bg-card)] border border-[var(--border-color)] rounded-2xl p-2 focus-within:border-[var(--text-secondary)] transition-all flex flex-col">
            <textarea 
              ref={textareaRef}
              value={inputVal}
              onChange={(e) => setInputVal(e.target.value)}
              onKeyDown={handleKeyDown}
              className="w-full bg-transparent border-none focus:ring-0 text-sm text-[var(--text-primary)] placeholder-[var(--text-secondary)] resize-none py-3 px-4 min-h-[52px] max-h-[160px] custom-scrollbar" 
              placeholder="Ask NEXUS AI..." 
              rows={1}
            />
            <div className="flex items-center justify-between px-3 pb-1 pt-0.5 mt-auto">
              <span className="text-[10px] text-[var(--text-secondary)] font-medium tabular-nums">
                {Math.ceil(inputVal.length / 4)} / {settings.maxTokens} tokens
              </span>
              <div className="flex items-center gap-2">
                <button onClick={onOpenAddSources} className="p-1.5 text-[var(--text-secondary)] hover:text-white transition-colors rounded-lg hover:bg-[var(--hover-state)]" title="Attach file">
                    <span className="material-symbols-outlined text-xl">add_circle</span>
                </button>
                <button 
                  onClick={handleSend}
                  disabled={!inputVal.trim()}
                  className="bg-white text-black p-1.5 rounded-lg hover:bg-[#D0D0D0] transition-colors active:scale-95 disabled:opacity-30 disabled:cursor-not-allowed"
                >
                    <span className="material-symbols-outlined font-bold text-xl">arrow_upward</span>
                </button>
              </div>
            </div>
          </div>
          <p className="text-center text-[10px] text-[var(--text-secondary)] mt-2">NEXUS may produce inaccurate information. Verify with cited sources.</p>
        </div>
      </div>
    </>
  );
}
