import { Link2, Search, Settings, Sparkles, X } from 'lucide-react';

interface HeaderProps {
  search: string;
  onSearchChange: (value: string) => void;
  onOpenSettings: () => void;
  isGmailConnected: boolean;
  emailSource: 'gmail_api' | 'mock_data';
  onConnectGmail: () => void;
}

export function Header({
  search,
  onSearchChange,
  onOpenSettings,
  isGmailConnected,
  emailSource,
  onConnectGmail,
}: HeaderProps) {
  const isLive = isGmailConnected && emailSource === 'gmail_api';

  return (
    <header className="sf-header">
      <div className="sf-header-inner">
        <div className="sf-brand">
          <div className="sf-logo" aria-hidden="true">
            <Sparkles size={18} />
          </div>
          <div>
            <span className="sf-brand-name">Sigmaflux</span>
            <span className="sf-brand-sub">AI Inbox Assistant</span>
          </div>
        </div>

        <div className="sf-search-wrap">
          <Search size={16} className="sf-search-icon" aria-hidden="true" />
          <input
            type="search"
            className="sf-search-input"
            placeholder="Search sender, subject, snippet, or AI reason..."
            value={search}
            onChange={(e) => onSearchChange(e.target.value)}
            aria-label="Search emails"
          />
          {search && (
            <button
              type="button"
              className="sf-search-clear"
              onClick={() => onSearchChange('')}
              aria-label="Clear search"
            >
              <X size={14} />
            </button>
          )}
        </div>

        <div className="sf-header-actions">
          <div
            className={`sf-mock-status ${isLive ? 'is-connected' : ''}`}
            title={
              isLive
                ? 'Connected to Gmail (read-only metadata).'
                : 'Using local mock data. Connect Gmail to load real emails.'
            }
          >
            <span
              className={`sf-mock-dot ${isLive ? 'is-connected' : ''}`}
              aria-hidden="true"
            />
            <span>{isLive ? 'Gmail Connected' : 'Mock Mode · Disconnected'}</span>
          </div>

          {!isGmailConnected && (
            <button
              type="button"
              className="sf-btn sf-btn-primary sf-connect-btn"
              onClick={onConnectGmail}
              title="Connect Gmail via Google OAuth (read-only)"
            >
              <Link2 size={14} />
              <span>Connect Gmail</span>
            </button>
          )}

          <button
            type="button"
            className="sf-icon-btn"
            onClick={onOpenSettings}
            aria-label="Dashboard settings"
            title="Settings"
          >
            <Settings size={18} />
          </button>
        </div>
      </div>
    </header>
  );
}
