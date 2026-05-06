import { useRef } from 'react';
import { useChatStore } from '../store/chatStore';
import { streamChat } from '../api/client';

const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 8);

export function useChatStream({ onChatError } = {}) {
  const store = useChatStore();
  const abortControllerRef = useRef(null);

  async function sendMessage(rawMessage, { regenerate = false } = {}) {
    const message = rawMessage.trim();
    if (!message) return;

    const selectedDocumentIds = store.documents
      .filter((document) => document.selected && document.status === 'ready')
      .map((document) => document.id);

    if (!selectedDocumentIds.length) {
      throw new Error('Add and index at least one document before sending a question.');
    }

    let chatId = store.activeChat;
    if (!chatId) {
      chatId = store.createChat(message.slice(0, 40) + (message.length > 40 ? '...' : ''));
    }

    const currentChat = store.chats.find((chat) => chat.id === chatId);
    const history = (currentChat?.messages || []).map((item) => ({
      role: item.role,
      content: item.content,
    }));

    if (!regenerate) {
      store.addMessage(chatId, {
        id: uid(),
        role: 'user',
        content: message,
        createdAt: Date.now(),
      });
    }

    const assistantMessageId = store.startAssistantMessage(chatId);
    store.clearCurrentRetrieval();
    store.setApiStatus('streaming');

    abortControllerRef.current = new AbortController();

    try {
      await streamChat(
        {
          chat_id: chatId,
          message,
          history,
          document_ids: selectedDocumentIds,
          model: store.selectedModel,
          settings: {
            temperature: store.settings.temperature,
            max_tokens: store.settings.maxTokens,
            system_prompt: store.settings.systemPrompt,
          },
          include_debug: store.settings.showRetrievalDebug,
        },
        {
          onRetrieval: (payload) => {
            store.setCurrentRetrieval(payload);
            store.setAssistantMetadata(chatId, assistantMessageId, payload);
          },
          onToken: ({ content }) => {
            store.appendAssistantContent(chatId, assistantMessageId, content);
          },
          onFinal: (payload) => {
            store.completeAssistantMessage(chatId, assistantMessageId, payload);
            store.setCurrentRetrieval(payload);
            store.setApiStatus('online');
          },
          onError: (payload) => {
            const detail = payload?.detail || 'Streaming error.';
            store.failAssistantMessage(chatId, assistantMessageId, detail);
            store.setApiStatus('error');
            onChatError?.(detail);
          },
        },
        abortControllerRef.current.signal,
      );
    } catch (error) {
      if (error.name === 'AbortError') {
        store.stopAssistantMessage(chatId, assistantMessageId);
        store.setApiStatus('online');
      } else {
        store.failAssistantMessage(chatId, assistantMessageId, error.message);
        store.setApiStatus('error');
        onChatError?.(error.message);
        throw error;
      }
    } finally {
      abortControllerRef.current = null;
    }
  }

  function stopGeneration() {
    abortControllerRef.current?.abort();
  }

  async function regenerate() {
    const currentChat = store.chats.find((chat) => chat.id === store.activeChat);
    if (!currentChat) return;

    const lastUserMessage = [...currentChat.messages].reverse().find((m) => m.role === 'user');
    if (!lastUserMessage) return;

    const lastAssistantMessage = [...currentChat.messages].reverse().find((m) => m.role === 'assistant');
    if (lastAssistantMessage) {
      store.removeMessage(store.activeChat, lastAssistantMessage.id);
    }

    try {
      await sendMessage(lastUserMessage.content, { regenerate: true });
    } catch {
      // errors are surfaced via onChatError
    }
  }

  return {
    sendMessage,
    stopGeneration,
    regenerate,
    isStreaming: store.apiStatus === 'streaming',
  };
}
