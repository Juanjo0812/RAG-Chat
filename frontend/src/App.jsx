import React, { useEffect, useState } from 'react';
import Sidebar from './components/Sidebar';
import SourcesDrawer from './components/SourcesDrawer';
import SettingsModal from './components/SettingsModal';
import AddSourcesModal from './components/AddSourcesModal';
import ChatArea from './components/ChatArea';
import { useChatStore } from './store/chatStore';
import { listDocuments } from './api/client';

function App() {
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [addSourcesOpen, setAddSourcesOpen] = useState(false);
  const { setDocuments, setApiStatus, loadChats } = useChatStore();

  useEffect(() => {
    let isActive = true;
    async function loadDocuments() {
      try {
        const payload = await listDocuments();
        if (!isActive) return;
        setDocuments(payload.items || []);
        setApiStatus('online');
      } catch {
        if (!isActive) return;
        setApiStatus('offline');
      }
    }
    loadDocuments();
    loadChats();
    return () => {
      isActive = false;
    };
  }, [setApiStatus, setDocuments, loadChats]);

  return (
    <div className="flex h-screen overflow-hidden bg-[#0D0D0D] font-['Inter'] text-[#E0E0E0] antialiased">
      <Sidebar
        onOpenSettings={() => setSettingsOpen(true)}
        onOpenAddSources={() => setAddSourcesOpen(true)}
      />

      <main className="relative flex min-w-0 flex-1 flex-col overflow-hidden border-x border-[#2A2A2A] bg-[var(--bg-main)]">
        <ChatArea onOpenAddSources={() => setAddSourcesOpen(true)} />
      </main>

      <SourcesDrawer />

      {settingsOpen && <SettingsModal onClose={() => setSettingsOpen(false)} />}
      {addSourcesOpen && <AddSourcesModal onClose={() => setAddSourcesOpen(false)} />}
    </div>
  );
}

export default App;
