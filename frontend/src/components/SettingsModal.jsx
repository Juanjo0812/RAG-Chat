import React, { useState } from 'react';
import { useChatStore } from '../store/chatStore';

export default function SettingsModal({ onClose }) {
  const { settings, updateSettings } = useChatStore();
  const [localSettings, setLocalSettings] = useState(settings);

  const handleSave = () => {
    updateSettings(localSettings);
    onClose();
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center modal-overlay" onClick={onClose}>
      <div className="bg-[var(--bg-card)] border border-[var(--border-color)] rounded-2xl w-full max-w-md mx-4 shadow-2xl" onClick={e => e.stopPropagation()}>
        <div className="flex items-center justify-between p-5 border-b border-[var(--border-color)]">
          <h2 className="text-sm font-bold text-white">Settings</h2>
          <button onClick={onClose} className="p-1 text-[var(--text-secondary)] hover:text-white rounded transition-colors">
            <span className="material-symbols-outlined text-lg">close</span>
          </button>
        </div>
        
        <div className="p-5 space-y-6">
          {/* Temperature */}
          <div>
            <div className="flex items-center justify-between mb-3">
              <label className="text-xs font-semibold text-[var(--text-primary)]">Temperature</label>
              <span className="text-xs font-bold text-white tabular-nums bg-[var(--bg-main)] px-2 py-0.5 rounded">
                {localSettings.temperature.toFixed(2)}
              </span>
            </div>
            <input 
              type="range" 
              min="0" max="100" 
              value={localSettings.temperature * 100}
              onChange={e => setLocalSettings(s => ({ ...s, temperature: e.target.value / 100 }))}
              className="w-full accent-white h-1 bg-[var(--border-color)] rounded-full appearance-none cursor-pointer" 
            />
            <div className="flex justify-between mt-1">
              <span className="text-[10px] text-[var(--text-secondary)]">Precise</span>
              <span className="text-[10px] text-[var(--text-secondary)]">Creative</span>
            </div>
          </div>

          {/* Max Tokens */}
          <div>
            <div className="flex items-center justify-between mb-3">
              <label className="text-xs font-semibold text-[var(--text-primary)]">Max Tokens</label>
              <span className="text-xs font-bold text-white tabular-nums bg-[var(--bg-main)] px-2 py-0.5 rounded">
                {localSettings.maxTokens}
              </span>
            </div>
            <input 
              type="range" 
              min="256" max="8192" step="256" 
              value={localSettings.maxTokens}
              onChange={e => setLocalSettings(s => ({ ...s, maxTokens: parseInt(e.target.value) }))}
              className="w-full accent-white h-1 bg-[var(--border-color)] rounded-full appearance-none cursor-pointer" 
            />
          </div>

          {/* System Prompt */}
          <div>
            <label className="text-xs font-semibold text-[var(--text-primary)] block mb-2">System Prompt</label>
            <textarea 
              value={localSettings.systemPrompt}
              onChange={e => setLocalSettings(s => ({ ...s, systemPrompt: e.target.value }))}
              className="w-full bg-[var(--bg-main)] border border-[var(--border-color)] text-xs text-[var(--text-primary)] rounded-lg p-3 resize-none h-24 focus:border-[var(--text-secondary)] focus:ring-0 custom-scrollbar" 
              placeholder="You are a helpful assistant..."
            />
          </div>
        </div>

        <div className="p-5 border-t border-[var(--border-color)] flex justify-end">
          <button onClick={handleSave} className="px-5 py-2 bg-white text-black text-xs font-bold rounded-lg hover:bg-[#D0D0D0] transition-colors active:scale-95">Save Settings</button>
        </div>
      </div>
    </div>
  );
}
