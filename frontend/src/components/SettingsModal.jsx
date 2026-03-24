import React, { useState } from 'react';
import { useChatStore } from '../store/chatStore';

export default function SettingsModal({ onClose }) {
  const { settings, updateSettings } = useChatStore();
  const [localSettings, setLocalSettings] = useState(settings);

  function handleSave() {
    updateSettings(localSettings);
    onClose();
  }

  return (
    <div className="modal-overlay fixed inset-0 z-50 flex items-center justify-center" onClick={onClose}>
      <div className="mx-4 w-full max-w-md rounded-2xl border border-[var(--border-color)] bg-[var(--bg-card)] shadow-2xl" onClick={(event) => event.stopPropagation()}>
        <div className="flex items-center justify-between border-b border-[var(--border-color)] p-5">
          <h2 className="text-sm font-bold text-white">Settings</h2>
          <button onClick={onClose} className="rounded p-1 text-[var(--text-secondary)] transition-colors hover:text-white">
            <span className="material-symbols-outlined text-lg">close</span>
          </button>
        </div>

        <div className="space-y-6 p-5">
          <div>
            <div className="mb-3 flex items-center justify-between">
              <label className="text-xs font-semibold text-[var(--text-primary)]">Temperature</label>
              <span className="rounded bg-[var(--bg-main)] px-2 py-0.5 text-xs font-bold tabular-nums text-white">
                {localSettings.temperature.toFixed(2)}
              </span>
            </div>
            <input
              type="range"
              min="0"
              max="100"
              value={localSettings.temperature * 100}
              onChange={(event) => setLocalSettings((current) => ({ ...current, temperature: event.target.value / 100 }))}
              className="h-1 w-full cursor-pointer appearance-none rounded-full bg-[var(--border-color)] accent-white"
            />
            <div className="mt-1 flex justify-between">
              <span className="text-[10px] text-[var(--text-secondary)]">Precise</span>
              <span className="text-[10px] text-[var(--text-secondary)]">Creative</span>
            </div>
          </div>

          <div>
            <div className="mb-3 flex items-center justify-between">
              <label className="text-xs font-semibold text-[var(--text-primary)]">Max Tokens</label>
              <span className="rounded bg-[var(--bg-main)] px-2 py-0.5 text-xs font-bold tabular-nums text-white">
                {localSettings.maxTokens}
              </span>
            </div>
            <input
              type="range"
              min="256"
              max="4096"
              step="128"
              value={localSettings.maxTokens}
              onChange={(event) => setLocalSettings((current) => ({ ...current, maxTokens: Number.parseInt(event.target.value, 10) }))}
              className="h-1 w-full cursor-pointer appearance-none rounded-full bg-[var(--border-color)] accent-white"
            />
          </div>

          <div>
            <label className="mb-2 block text-xs font-semibold text-[var(--text-primary)]">System Prompt</label>
            <textarea
              value={localSettings.systemPrompt}
              onChange={(event) => setLocalSettings((current) => ({ ...current, systemPrompt: event.target.value }))}
              className="custom-scrollbar h-28 w-full resize-none rounded-lg border border-[var(--border-color)] bg-[var(--bg-main)] p-3 text-xs text-[var(--text-primary)] focus:border-[var(--text-secondary)] focus:ring-0"
              placeholder="You are a grounded assistant..."
            />
          </div>

          <label className="flex items-center justify-between rounded-xl border border-[var(--border-color)] bg-[var(--bg-main)] px-3 py-3 text-xs text-[var(--text-primary)]">
            <span>Show retrieval debug scores</span>
            <input
              type="checkbox"
              checked={localSettings.showRetrievalDebug}
              onChange={(event) => setLocalSettings((current) => ({ ...current, showRetrievalDebug: event.target.checked }))}
              className="h-4 w-4 rounded border-[var(--border-color)] bg-transparent accent-white"
            />
          </label>
        </div>

        <div className="flex justify-end border-t border-[var(--border-color)] p-5">
          <button onClick={handleSave} className="rounded-lg bg-white px-5 py-2 text-xs font-bold text-black transition-colors hover:bg-[#D0D0D0] active:scale-95">
            Save Settings
          </button>
        </div>
      </div>
    </div>
  );
}
