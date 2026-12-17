import { useState } from "react";

import ChatPage from "./components/ChatPage.jsx";
import Sidebar from "./components/Sidebar.jsx";
import { useChat } from "./hooks/useChat.js";
import { useDocuments } from "./hooks/useDocuments.js";

export default function App() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const documents = useDocuments();
  const chat = useChat();

  const handleUpload = async (file) => {
    const uploaded = await documents.upload(file);
    if (uploaded) {
      setSidebarOpen(false);
    }
  };

  const handleNewChat = async () => {
    await chat.newChat();
    setSidebarOpen(false);
  };

  return (
    <div className="flex h-screen min-h-[560px] overflow-hidden bg-white text-ink">
      <Sidebar
        documents={documents.documents}
        loading={documents.loading}
        uploading={documents.uploading}
        uploadProgress={documents.uploadProgress}
        error={documents.error}
        onUpload={handleUpload}
        onDelete={documents.remove}
        onNewChat={handleNewChat}
        open={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
      />
      <ChatPage
        messages={chat.messages}
        sending={chat.sending}
        error={chat.error}
        onAsk={chat.ask}
        onOpenSidebar={() => setSidebarOpen(true)}
      />
    </div>
  );
}
