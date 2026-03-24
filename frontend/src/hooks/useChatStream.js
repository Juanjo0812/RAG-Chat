import { useChatStore } from '../store/chatStore';
import { streamChat } from '../api/client';

const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 8);

export function useChatStream() {
  const store = useChatStore();

  async function sendMessage(rawMessage) {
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

    store.addMessage(chatId, {
      id: uid(),
      role: 'user',
      content: message,
      createdAt: Date.now(),
    });

    const assistantMessageId = store.startAssistantMessage(chatId);
    store.clearCurrentRetrieval();
    store.setApiStatus('streaming');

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
          },
        },
      );
    } catch (error) {
      store.failAssistantMessage(chatId, assistantMessageId, error.message);
      store.setApiStatus('error');
      throw error;
    }
  }

  return {
    sendMessage,
    isStreaming: store.apiStatus === 'streaming',
  };
}
