import React, { useState } from 'react';
import Sidebar from './components/Sidebar';
import SourcesDrawer from './components/SourcesDrawer';
import SettingsModal from './components/SettingsModal';
import AddSourcesModal from './components/AddSourcesModal';
import ChatArea from './components/ChatArea';
import { useChatStore } from './store/chatStore';

function App() {
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [addSourcesOpen, setAddSourcesOpen] = useState(false);

  return (
    <div className="flex h-screen bg-[#0D0D0D] text-[#E0E0E0] font-['Inter'] antialiased overflow-hidden">
      <Sidebar 
        onOpenSettings={() => setSettingsOpen(true)} 
        onOpenAddSources={() => setAddSourcesOpen(true)} 
      />
      
      <main className="flex-1 flex flex-col min-w-0 bg-[var(--bg-main)] relative border-x border-[#2A2A2A]">
        <ChatArea onOpenAddSources={() => setAddSourcesOpen(true)} />
      </main>

      <SourcesDrawer />

      {settingsOpen && <SettingsModal onClose={() => setSettingsOpen(false)} />}
      {addSourcesOpen && <AddSourcesModal onClose={() => setAddSourcesOpen(false)} />}
      
      <div id="toast-container" className="fixed bottom-6 right-6 z-[60] space-y-2"></div>
    </div>
  );
}

export default App;
