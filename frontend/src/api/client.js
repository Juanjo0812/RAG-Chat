const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';

async function parseJson(response) {
  const text = await response.text();
  if (!text) return {};
  try {
    return JSON.parse(text);
  } catch {
    return { detail: text };
  }
}

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, options);
  if (!response.ok) {
    const payload = await parseJson(response);
    throw new Error(payload.detail || payload.message || 'Request failed.');
  }
  return parseJson(response);
}

export function listDocuments(page = 1, pageSize = 100) {
  return request(`/documents?page=${page}&page_size=${pageSize}`);
}

export function uploadFiles(files) {
  const formData = new FormData();
  files.forEach((file) => formData.append('files', file));
  return request('/files', { method: 'POST', body: formData });
}

export function createIngestion(fileIds) {
  return request('/ingestions', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ file_ids: fileIds }),
  });
}

export function getIngestion(jobId) {
  return request(`/ingestions/${jobId}`);
}

export function listChats() {
  return request('/chats');
}

export function getChatMessages(chatId) {
  return request(`/chats/${chatId}/messages`);
}

export function deleteChat(chatId) {
  return request(`/chats/${chatId}`, { method: 'DELETE' });
}

export function deleteDocument(documentId) {
  return request(`/documents/${documentId}`, { method: 'DELETE' });
}

function parseEventBlock(block) {
  const lines = block.split('\n');
  let event = 'message';
  const dataLines = [];
  lines.forEach((line) => {
    if (line.startsWith('event:')) {
      event = line.slice(6).trim();
    }
    if (line.startsWith('data:')) {
      dataLines.push(line.slice(5).trim());
    }
  });
  const raw = dataLines.join('\n');
  let data = {};
  try {
    data = raw ? JSON.parse(raw) : {};
  } catch {
    data = { detail: raw };
  }
  return { event, data };
}

export async function streamChat(payload, handlers, signal) {
  const response = await fetch(`${API_BASE}/chat/messages/stream`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
    signal,
  });

  if (!response.ok || !response.body) {
    const errorPayload = await parseJson(response);
    throw new Error(errorPayload.detail || 'Unable to stream chat response.');
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = '';

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });

    let boundaryIndex = buffer.indexOf('\n\n');
    while (boundaryIndex >= 0) {
      const block = buffer.slice(0, boundaryIndex).trim();
      buffer = buffer.slice(boundaryIndex + 2);
      if (block) {
        const parsed = parseEventBlock(block);
        if (parsed.event === 'retrieval' && handlers.onRetrieval) handlers.onRetrieval(parsed.data);
        if (parsed.event === 'token' && handlers.onToken) handlers.onToken(parsed.data);
        if (parsed.event === 'final' && handlers.onFinal) handlers.onFinal(parsed.data);
        if (parsed.event === 'error' && handlers.onError) handlers.onError(parsed.data);
        if (parsed.event === 'done') return;
      }
      boundaryIndex = buffer.indexOf('\n\n');
    }
  }
}
