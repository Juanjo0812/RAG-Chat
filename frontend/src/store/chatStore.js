import { create } from 'zustand';
import { deleteChat as apiDeleteChat, listChats } from '../api/client';

const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);

export const MODEL_OPTIONS = [
  { id: 'groq:llama-3.1-8b-instant', label: 'Groq / Llama 3.1 8B', note: 'Fast and cheap' },
  { id: 'openrouter:meta-llama/llama-3.1-8b-instruct:free', label: 'OpenRouter / Llama 3.1 8B', note: 'Free pool' },
  { id: 'heuristic', label: 'Fallback / Heuristic', note: 'No API key required' },
];

function mergeDocuments(existing, incoming) {
  const currentById = new Map(existing.map((document) => [document.id, document]));
  return incoming.map((document) => {
    const previous = currentById.get(document.id);
    return {
      ...document,
      selected: previous ? previous.selected : document.status === 'ready',
    };
  });
}

function updateChat(chats, chatId, transform) {
  return chats.map((chat) => {
    if (chat.id !== chatId) return chat;
    return transform(chat);
  });
}

export const useChatStore = create((set, get) => ({
  chats: [],
  activeChat: null,
  sourcesOpen: true,
  sidebarOpen: true,
  selectedModel: MODEL_OPTIONS[0].id,
  apiStatus: 'idle',
  currentRetrieval: null,
  documents: [],
  ingestions: {},
  settings: {
    temperature: 0.3,
    maxTokens: 1024,
    systemPrompt: 'You are a grounded assistant. Answer only from the provided sources and cite them with [1], [2], etc.',
    showRetrievalDebug: true,
  },

  createChat: (title = 'New Chat') => {
    const chat = { id: uid(), title, messages: [], createdAt: Date.now() };
    set((state) => ({
      chats: [chat, ...state.chats],
      activeChat: chat.id,
    }));
    return chat.id;
  },

  setActiveChat: (id) => set({ activeChat: id }),

  setChats: (sessions) => set((state) => {
    const existingById = new Map(state.chats.map((chat) => [chat.id, chat]));
    const merged = sessions.map((session) => {
      const existing = existingById.get(session.id);
      return {
        ...session,
        messages: existing ? existing.messages : [],
        title: session.title || existing?.title || 'Untitled Chat',
        createdAt: existing?.createdAt || session.created_at || Date.now(),
      };
    });
    const newIds = new Set(sessions.map((s) => s.id));
    const preserved = state.chats.filter((chat) => !newIds.has(chat.id));
    return { chats: [...merged, ...preserved] };
  }),

  loadChats: async () => {
    try {
      const payload = await listChats();
      const sessions = payload.items || [];
      get().setChats(sessions);
    } catch {
      // silently fail — chat list is not critical
    }
  },

  deleteChat: async (id) => {
    try {
      await apiDeleteChat(id);
    } catch {
      // proceed with local removal even if API fails
    }
    set((state) => {
      const chats = state.chats.filter((chat) => chat.id !== id);
      return {
        chats,
        activeChat: state.activeChat === id ? (chats[0]?.id || null) : state.activeChat,
      };
    });
  },

  clearAllChats: () => set({ chats: [], activeChat: null, currentRetrieval: null }),

  addMessage: (chatId, message) => set((state) => ({
    chats: updateChat(state.chats, chatId, (chat) => ({
      ...chat,
      messages: [...chat.messages, message],
    })),
  })),

  startAssistantMessage: (chatId) => {
    const messageId = uid();
    set((state) => ({
      chats: updateChat(state.chats, chatId, (chat) => ({
        ...chat,
        messages: [
          ...chat.messages,
          {
            id: messageId,
            role: 'assistant',
            content: '',
            createdAt: Date.now(),
            citations: [],
            retrievalDebug: [],
            supportLevel: null,
            standaloneQuery: null,
            streaming: true,
            error: null,
          },
        ],
      })),
    }));
    return messageId;
  },

  appendAssistantContent: (chatId, messageId, chunk) => set((state) => ({
    chats: updateChat(state.chats, chatId, (chat) => ({
      ...chat,
      messages: chat.messages.map((message) => (
        message.id === messageId
          ? { ...message, content: `${message.content}${chunk}` }
          : message
      )),
    })),
  })),

  setAssistantMetadata: (chatId, messageId, payload) => set((state) => ({
    chats: updateChat(state.chats, chatId, (chat) => ({
      ...chat,
      messages: chat.messages.map((message) => (
        message.id === messageId
          ? {
              ...message,
              citations: payload.citations || message.citations || [],
              retrievalDebug: payload.retrieval_debug || message.retrievalDebug || [],
              supportLevel: payload.support_level || message.supportLevel || null,
              standaloneQuery: payload.standalone_query || message.standaloneQuery || null,
            }
          : message
      )),
    })),
  })),

  completeAssistantMessage: (chatId, messageId, payload) => set((state) => ({
    chats: updateChat(state.chats, chatId, (chat) => ({
      ...chat,
      messages: chat.messages.map((message) => (
        message.id === messageId
          ? {
              ...message,
              content: payload.answer || message.content,
              citations: payload.citations || [],
              retrievalDebug: payload.retrieval_debug || [],
              supportLevel: payload.support_level || null,
              standaloneQuery: payload.standalone_query || null,
              streaming: false,
              error: null,
            }
          : message
      )),
    })),
  })),

  stopAssistantMessage: (chatId, messageId) => set((state) => ({
    chats: updateChat(state.chats, chatId, (chat) => ({
      ...chat,
      messages: chat.messages.map((message) => (
        message.id === messageId
          ? { ...message, streaming: false }
          : message
      )),
    })),
  })),

  failAssistantMessage: (chatId, messageId, error) => set((state) => ({
    chats: updateChat(state.chats, chatId, (chat) => ({
      ...chat,
      messages: chat.messages.map((message) => (
        message.id === messageId
          ? {
              ...message,
              content: error,
              streaming: false,
              error,
            }
          : message
      )),
    })),
  })),

  removeMessage: (chatId, messageId) => set((state) => ({
    chats: updateChat(state.chats, chatId, (chat) => ({
      ...chat,
      messages: chat.messages.filter((message) => message.id !== messageId),
    })),
  })),

  updateChatTitle: (chatId, title) => set((state) => ({
    chats: state.chats.map((chat) => (chat.id === chatId ? { ...chat, title } : chat)),
  })),

  setDocuments: (documents) => set((state) => ({
    documents: mergeDocuments(state.documents, documents),
  })),

  upsertDocuments: (documents) => set((state) => {
    const merged = new Map(state.documents.map((document) => [document.id, document]));
    documents.forEach((document) => {
      const previous = merged.get(document.id);
      merged.set(document.id, {
        ...document,
        selected: previous ? previous.selected : document.status === 'ready',
      });
    });
    return {
      documents: Array.from(merged.values()).sort(
        (left, right) => new Date(right.uploaded_at) - new Date(left.uploaded_at),
      ),
    };
  }),

  toggleDocumentSelection: (documentId) => set((state) => ({
    documents: state.documents.map((document) => (
      document.id === documentId
        ? { ...document, selected: !document.selected }
        : document
    )),
  })),

  setAllReadyDocumentsSelected: (selected) => set((state) => ({
    documents: state.documents.map((document) => (
      document.status === 'ready' ? { ...document, selected } : document
    )),
  })),

  updateIngestion: (job) => set((state) => ({
    ingestions: { ...state.ingestions, [job.id]: job },
  })),

  setApiStatus: (apiStatus) => set({ apiStatus }),
  clearCurrentRetrieval: () => set({ currentRetrieval: null }),
  setCurrentRetrieval: (payload) => set({ currentRetrieval: payload }),

  toggleSidebar: () => set((state) => ({ sidebarOpen: !state.sidebarOpen })),
  toggleSources: () => set((state) => ({ sourcesOpen: !state.sourcesOpen })),
  setModel: (model) => set({ selectedModel: model }),
  updateSettings: (newSettings) => set((state) => ({ settings: { ...state.settings, ...newSettings } })),
}));
