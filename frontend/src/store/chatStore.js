import { create } from 'zustand';

const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);

export const useChatStore = create((set, get) => ({
  chats: [],
  activeChat: null,
  sourcesOpen: true,
  sidebarOpen: true,
  selectedModel: 'Groq — Llama 3',
  settings: {
    temperature: 0.3,
    maxTokens: 4096,
    systemPrompt: 'You are a helpful assistant that answers questions based on the provided sources. You must cite your sources inside square brackets.',
  },
  sources: [],
  
  // Actions
  createChat: (title = 'New Chat') => {
    const chat = { id: uid(), title, messages: [], createdAt: Date.now() };
    set((state) => ({
      chats: [chat, ...state.chats],
      activeChat: chat.id
    }));
    return chat.id;
  },
  
  setActiveChat: (id) => set({ activeChat: id }),
  
  deleteChat: (id) => set((state) => {
    const newChats = state.chats.filter(c => c.id !== id);
    return {
      chats: newChats,
      activeChat: state.activeChat === id ? (newChats[0]?.id || null) : state.activeChat
    };
  }),

  clearAllChats: () => set({ chats: [], activeChat: null, sources: [] }),
  
  addMessage: (chatId, role, content, sources = []) => set((state) => ({
    chats: state.chats.map(chat => {
      if (chat.id === chatId) {
        return {
          ...chat,
          messages: [...chat.messages, { role, content, sources }]
        };
      }
      return chat;
    })
  })),

  updateChatTitle: (chatId, title) => set((state) => ({
    chats: state.chats.map(chat => chat.id === chatId ? { ...chat, title } : chat)
  })),

  addSources: (newSources) => set((state) => {
    const updatedSources = [...state.sources];
    newSources.forEach(s => {
      if (!updatedSources.includes(s)) updatedSources.push(s);
    });
    return { sources: updatedSources };
  }),

  toggleSidebar: () => set((state) => ({ sidebarOpen: !state.sidebarOpen })),
  toggleSources: () => set((state) => ({ sourcesOpen: !state.sourcesOpen })),
  setModel: (model) => set({ selectedModel: model }),
  updateSettings: (newSettings) => set((state) => ({ settings: { ...state.settings, ...newSettings } }))
}));
