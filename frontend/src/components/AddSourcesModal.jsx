import React, { useRef, useState } from 'react';
import { createIngestion, getIngestion, listDocuments, uploadFiles } from '../api/client';
import { useChatStore } from '../store/chatStore';

const MAX_FILE_SIZE_MB = 50;
const MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024;

function wait(ms) {
  return new Promise((resolve) => {
    window.setTimeout(resolve, ms);
  });
}

function validateFileSize(file) {
  if (file.size > MAX_FILE_SIZE_BYTES) {
    return `${file.name} exceeds the ${MAX_FILE_SIZE_MB}MB limit.`;
  }
  return null;
}

export default function AddSourcesModal({ onClose }) {
  const [files, setFiles] = useState([]);
  const [isWorking, setIsWorking] = useState(false);
  const [statusMessage, setStatusMessage] = useState('Upload files and create indexed chunks for retrieval.');
  const [error, setError] = useState('');
  const fileInputRef = useRef(null);
  const { upsertDocuments, updateIngestion, setApiStatus } = useChatStore();

  function filterValidFiles(selectedFiles) {
    const validFiles = [];
    const errors = [];
    for (const file of selectedFiles) {
      const error = validateFileSize(file);
      if (error) {
        errors.push(error);
      } else {
        validFiles.push(file);
      }
    }
    return { validFiles, errors };
  }

  function handleFileChange(event) {
    if (event.target.files) {
      const selected = Array.from(event.target.files);
      const { validFiles, errors } = filterValidFiles(selected);
      if (errors.length > 0) {
        setError(errors.join(' '));
      }
      if (validFiles.length > 0) {
        setFiles((previous) => [...previous, ...validFiles]);
      }
    }
  }

  function handleDrop(event) {
    event.preventDefault();
    if (event.dataTransfer.files) {
      const selected = Array.from(event.dataTransfer.files);
      const { validFiles, errors } = filterValidFiles(selected);
      if (errors.length > 0) {
        setError(errors.join(' '));
      }
      if (validFiles.length > 0) {
        setFiles((previous) => [...previous, ...validFiles]);
      }
    }
  }

  function removeFile(index) {
    setFiles((current) => current.filter((_, itemIndex) => itemIndex !== index));
  }

  async function handleUpload() {
    if (!files.length || isWorking) return;
    const { validFiles, errors } = filterValidFiles(files);
    if (validFiles.length === 0) {
      setError(errors.join(' ') || 'No valid files to upload.');
      return;
    }
    setError('');
    setIsWorking(true);
    setStatusMessage('Uploading files...');

    try {
      const uploaded = await uploadFiles(validFiles);
      upsertDocuments(uploaded.items || []);

      setStatusMessage('Indexing and chunking documents...');
      const job = await createIngestion((uploaded.items || []).map((item) => item.id));
      updateIngestion(job);

      let currentJob = job;
      for (let attempt = 0; attempt < 40; attempt += 1) {
        if (!['queued', 'processing'].includes(currentJob.status)) break;
        await wait(750);
        currentJob = await getIngestion(job.id);
        updateIngestion(currentJob);
      }

      const refreshed = await listDocuments();
      upsertDocuments(refreshed.items || []);
      setApiStatus('online');

      if (currentJob.status === 'failed') {
        throw new Error((currentJob.errors || []).join(' ') || 'Ingestion failed.');
      }

      setStatusMessage(`Indexed ${currentJob.chunks_created || 0} chunks successfully.`);
      window.setTimeout(onClose, 600);
    } catch (uploadError) {
      setApiStatus('error');
      setError(uploadError.message);
      setStatusMessage('Upload or indexing failed.');
    } finally {
      setIsWorking(false);
    }
  }

  return (
    <div className="modal-overlay fixed inset-0 z-50 flex items-center justify-center" onClick={isWorking ? undefined : onClose}>
      <div className="mx-4 w-full max-w-md rounded-2xl border border-[var(--border-color)] bg-[var(--bg-card)] shadow-2xl" onClick={(event) => event.stopPropagation()}>
        <div className="flex items-center justify-between border-b border-[var(--border-color)] p-5">
          <h2 className="text-sm font-bold text-white">Add Sources</h2>
          <button onClick={isWorking ? undefined : onClose} className="rounded p-1 text-[var(--text-secondary)] transition-colors hover:text-white">
            <span className="material-symbols-outlined text-lg">close</span>
          </button>
        </div>

        <div className="p-5">
          <div
            onDragOver={(event) => event.preventDefault()}
            onDrop={handleDrop}
            onClick={() => !isWorking && fileInputRef.current?.click()}
            className="cursor-pointer rounded-xl border-2 border-dashed border-[var(--border-color)] p-10 text-center transition-colors hover:border-[var(--text-secondary)]"
          >
            <span className="material-symbols-outlined mb-3 block text-3xl text-[var(--text-secondary)]">cloud_upload</span>
            <p className="mb-1 text-sm font-medium text-white">Drop files here or click to browse</p>
            <p className="text-[10px] text-[var(--text-secondary)]">Supports PDF, TXT, MD, DOCX</p>
            <input
              ref={fileInputRef}
              type="file"
              multiple
              accept=".pdf,.txt,.md,.docx"
              className="hidden"
              onChange={handleFileChange}
            />
          </div>

          <div className="custom-scrollbar mt-4 max-h-40 space-y-2 overflow-y-auto">
            {files.map((file, index) => (
              <div key={`${file.name}-${index}`} className="flex items-center justify-between rounded-lg border border-[var(--border-color)] bg-[var(--bg-main)] px-3 py-2">
                <div className="min-w-0">
                  <div className="truncate text-xs text-white">{file.name}</div>
                  <div className="text-[10px] text-[var(--text-secondary)]">{(file.size / 1024).toFixed(1)} KB</div>
                </div>
                <button onClick={() => removeFile(index)} className="text-[var(--text-secondary)] transition-colors hover:text-red-400">
                  <span className="material-symbols-outlined text-base">close</span>
                </button>
              </div>
            ))}
          </div>

          <div className="mt-4 rounded-xl border border-[var(--border-color)] bg-[var(--bg-main)] p-3 text-xs text-[var(--text-secondary)]">
            {statusMessage}
            {error && <div className="mt-2 text-red-300">{error}</div>}
          </div>
        </div>

        <div className="flex justify-end gap-3 border-t border-[var(--border-color)] p-5">
          <button onClick={onClose} disabled={isWorking} className="px-4 py-2 text-xs text-[var(--text-secondary)] transition-colors hover:text-white disabled:opacity-40">
            Cancel
          </button>
          <button
            onClick={handleUpload}
            disabled={files.length === 0 || isWorking}
            className="rounded-lg bg-white px-5 py-2 text-xs font-bold text-black transition-colors hover:bg-[#D0D0D0] active:scale-95 disabled:cursor-not-allowed disabled:opacity-30"
          >
            {isWorking ? 'Working...' : 'Upload and Index'}
          </button>
        </div>
      </div>
    </div>
  );
}
