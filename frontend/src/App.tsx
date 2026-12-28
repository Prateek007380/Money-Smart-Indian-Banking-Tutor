import React, { useEffect, useState } from "react";
import {
  Plus,
  LockKeyhole,
  MessageSquare,
  FileSpreadsheet,
  Mic,
  BookOpen,
  Sparkles,
  WifiOff,
  LogOut,
  Menu,
  ShieldCheck,
  X,
} from "lucide-react";
import { clearAuth, getStoredAuth } from "./services/api";
import type { AuthUser } from "./types/banking";
import { AuthView } from "./components/AuthView";
import { ChatTutorView } from "./components/ChatTutorView";
import { StatementAnalyzerView } from "./components/StatementAnalyzerView";
import { VoiceTutorView } from "./components/VoiceTutorView";
import { KnowledgeBaseView } from "./components/KnowledgeBaseView";
import { SmartLanguageToolsView } from "./components/SmartLanguageToolsView";
import { OfflineTutorView } from "./components/OfflineTutorView";

type TabId = "chat" | "statements" | "voice" | "language" | "knowledge" | "offline";

export default function App() {
  const initial = getStoredAuth();
  const [user, setUser] = useState<AuthUser | null>(initial.token ? initial.user : null);
  const [activeTab, setActiveTab] = useState<TabId>("chat");
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [chatVersion, setChatVersion] = useState(0);

  useEffect(() => {
    if (!mobileMenuOpen) return;
    const closeOnEscape = (event: KeyboardEvent) => {
      if (event.key === "Escape") setMobileMenuOpen(false);
    };
    window.addEventListener("keydown", closeOnEscape);
    return () => window.removeEventListener("keydown", closeOnEscape);
  }, [mobileMenuOpen]);

  if (!user) {
    return <AuthView onSuccess={(u) => setUser(u)} />;
  }

  const navItems: { id: TabId; label: string; icon: React.ReactNode }[] = [
    { id: "chat", label: "Banking Tutor", icon: <MessageSquare size={18} /> },
    { id: "statements", label: "Statements & Cheques", icon: <FileSpreadsheet size={18} /> },
    { id: "voice", label: "Voice Tutor", icon: <Mic size={18} /> },
    { id: "language", label: "Language Tools", icon: <Sparkles size={18} /> },
    { id: "knowledge", label: "Knowledge Library", icon: <BookOpen size={18} /> },
    { id: "offline", label: "Offline Tutor", icon: <WifiOff size={18} /> },
  ];

  const handleLogout = () => {
    clearAuth();
    setUser(null);
  };

  return (
    <div className="app-shell">
      {mobileMenuOpen && <button className="nav-backdrop" aria-label="Close navigation" onClick={() => setMobileMenuOpen(false)} />}
      <aside className={`sidebar ${mobileMenuOpen ? "open" : ""}`} aria-label="Primary Navigation">
        <button type="button" className="close-nav" aria-label="Close navigation" onClick={() => setMobileMenuOpen(false)}><X size={20} /></button>
        <div className="brand">
          <div className="brand-icon">
            <ShieldCheck size={23} />
          </div>
          <div>
            <h1>Money-Smart</h1>
            <span>Indian Banking Tutor</span>
          </div>
        </div>

        <button type="button" className="new-chat" onClick={() => {
          setActiveTab("chat");
          setChatVersion(v => v + 1);
          setMobileMenuOpen(false);
        }}>
          <Plus size={18} /> New chat
        </button>
        <div className="nav-section-label">Learning workspace</div>
        <nav className="nav-list">
          {navItems.map((item) => (
            <button
              key={item.id}
              type="button"
              className={`nav-btn ${activeTab === item.id ? "active" : ""}`}
              aria-current={activeTab === item.id ? "page" : undefined}
              onClick={() => {
                setActiveTab(item.id);
                setMobileMenuOpen(false);
              }}
            >
              {item.icon}
              {item.label}
            </button>
          ))}
        </nav>

        <div className="user-card">
          <div className="profile-line">
            <div className="profile-avatar" aria-hidden="true">{user.display_name?.charAt(0).toUpperCase() || "U"}</div>
            <div><strong>{user.display_name}</strong><div><span className="role-pill">{user.role}</span></div></div>
          </div>
          <button type="button" className="sign-out" onClick={handleLogout}>
            <LogOut size={15} /> Sign Out
          </button>
        </div>
      </aside>

      <div className="main-area">
        <header className="topbar">
          <button
            type="button"
            className="mobile-menu-btn"
            aria-label="Toggle navigation menu"
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
          >
            <Menu size={20} />
          </button>
          <div className="workspace-crumb">Workspace <span>/</span> <strong>{navItems.find(item => item.id === activeTab)?.label}</strong></div>
          <details className="safety-details">
            <summary className="safety-banner" aria-label="Safety guidelines"><LockKeyhole size={15} /> <span>Safety guidelines</span></summary>
            <div className="safety-popover">Never share UPI PINs, OTPs, CVVs or passwords. Use synthetic demo data only.</div>
          </details>
        </header>

        <main className="page-content">
          {activeTab === "chat" && <ChatTutorView key={chatVersion} />}
          {activeTab === "statements" && <StatementAnalyzerView />}
          {activeTab === "voice" && <VoiceTutorView />}
          {activeTab === "language" && <SmartLanguageToolsView />}
          {activeTab === "knowledge" && <KnowledgeBaseView userRole={user.role} />}
          {activeTab === "offline" && <OfflineTutorView />}
        </main>
      </div>
    </div>
  );
}
