import { useEffect, useMemo, useState } from 'react';
import type {
  DashboardCategory,
  DashboardPreferences,
  EmailItem,
  FilterState,
} from './types/email';
import {
  CATEGORY_META,
  CATEGORY_ORDER,
  computeAttentionCounts,
  filterEmails,
} from './utils/emailHelpers';
import { Header } from './components/Header';
import { AttentionSummary } from './components/AttentionSummary';
import { FilterBar } from './components/FilterBar';
import { PriorityInbox } from './components/PriorityInbox';
import { CategorySection } from './components/CategorySection';
import { EmailDetailModal } from './components/EmailDetailModal';
import { ReplyComposerModal } from './components/ReplyComposerModal';
import { SettingsModal } from './components/SettingsModal';

const API_BASE = 'http://127.0.0.1:8000';

interface AuthStatus {
  connected: boolean;
  credentials_configured: boolean;
  client_type: string;
  scopes: string[];
}

interface EmailsResponse {
  emails: EmailItem[];
  total: number;
  source: 'gmail_api' | 'mock_data';
}

async function fetchAuthStatus(): Promise<AuthStatus> {
  const response = await fetch(`${API_BASE}/api/auth/status`);
  if (!response.ok) {
    throw new Error(`Auth status failed: ${response.status}`);
  }
  return response.json();
}

async function fetchEmails(): Promise<EmailsResponse> {
  const response = await fetch(`${API_BASE}/api/emails`);

  if (!response.ok) {
    throw new Error(`API request failed: ${response.status}`);
  }

  return response.json();
}

const DEFAULT_FILTERS: FilterState = {
  search: '',
  sender: '',
  subject: '',
  category: 'all',
  priority: 'all',
  actionStatus: 'all',
  date: 'all',
  quickAttention: 'none',
};

const getDefaultCategoryOpenState = (): Record<DashboardCategory, boolean> => ({
  important_updates: CATEGORY_META.important_updates.defaultOpen,
  useful_opportunities: CATEGORY_META.useful_opportunities.defaultOpen,
  needs_review: CATEGORY_META.needs_review.defaultOpen,
  promotions: CATEGORY_META.promotions.defaultOpen,
  routine_low_priority: CATEGORY_META.routine_low_priority.defaultOpen,
  spam_suspicious: CATEGORY_META.spam_suspicious.defaultOpen,
});

export function App() {
  const [emails, setEmails] = useState<EmailItem[]>([]);
  const [emailSource, setEmailSource] = useState<'gmail_api' | 'mock_data'>('mock_data');
  const [authStatus, setAuthStatus] = useState<AuthStatus>({
    connected: false,
    credentials_configured: false,
    client_type: 'missing',
    scopes: [],
  });
  const [authError, setAuthError] = useState<string | null>(null);
  const [filters, setFilters] = useState<FilterState>(DEFAULT_FILTERS);
  const [preferences, setPreferences] = useState<DashboardPreferences>({
    showCompleted: true,
    collapseLowPriorityByDefault: true,
  });
  const [openCategories, setOpenCategories] = useState<
    Record<DashboardCategory, boolean>
  >(getDefaultCategoryOpenState);

  const [selectedEmailId, setSelectedEmailId] = useState<string | null>(null);
  const [replyEmailId, setReplyEmailId] = useState<string | null>(null);
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [toastMessage, setToastMessage] = useState<string | null>(null);

  const showToast = (msg: string) => {
    setToastMessage(msg);
    window.setTimeout(() => {
      setToastMessage((curr) => (curr === msg ? null : curr));
    }, 3200);
  };

  useEffect(() => {
    let active = true;

    const params = new URLSearchParams(window.location.search);
    const authParam = params.get('auth');
    const reasonParam = params.get('reason');

    if (authParam === 'success') {
      showToast('Gmail connected (read-only)');
      window.history.replaceState({}, '', window.location.pathname);
    } else if (authParam === 'error') {
      setAuthError(
        `Gmail authentication failed${reasonParam ? ` (${reasonParam})` : ''}. Showing mock fallback.`
      );
      window.history.replaceState({}, '', window.location.pathname);
    }

    Promise.allSettled([fetchAuthStatus(), fetchEmails()]).then(
      ([statusResult, emailsResult]) => {
        if (!active) return;

        if (statusResult.status === 'fulfilled') {
          setAuthStatus(statusResult.value);
        }

        if (emailsResult.status === 'fulfilled') {
          setEmails(emailsResult.value.emails);
          setEmailSource(emailsResult.value.source);
        } else {
          console.error('Failed to load emails:', emailsResult.reason);
          setAuthError('Could not load emails from backend API.');
        }
      }
    );

    return () => {
      active = false;
    };
  }, []);

  const attentionCounts = useMemo(() => computeAttentionCounts(emails), [emails]);

  const filteredEmails = useMemo(
    () => filterEmails(emails, filters, preferences.showCompleted),
    [emails, filters, preferences.showCompleted]
  );

  const priorityEmails = useMemo(
    () => filteredEmails.filter((e) => e.isPriorityInbox),
    [filteredEmails]
  );

  const emailsByCategory = useMemo(() => {
    const grouped: Record<DashboardCategory, EmailItem[]> = {
      important_updates: [],
      useful_opportunities: [],
      needs_review: [],
      promotions: [],
      routine_low_priority: [],
      spam_suspicious: [],
    };
    for (const email of filteredEmails) {
      grouped[email.category].push(email);
    }
    return grouped;
  }, [filteredEmails]);

  const selectedEmail = useMemo(
    () => emails.find((e) => e.id === selectedEmailId) ?? null,
    [emails, selectedEmailId]
  );

  const replyEmail = useMemo(
    () => emails.find((e) => e.id === replyEmailId) ?? null,
    [emails, replyEmailId]
  );

  const handleToggleDone = (id: string) => {
    setEmails((prev) =>
      prev.map((item) => {
        if (item.id !== id) return item;
        const nextDone = !item.isDone;
        showToast(
          nextDone
            ? 'Marked done (frontend state only)'
            : 'Reopened in frontend state'
        );
        return { ...item, isDone: nextDone };
      })
    );
  };

  const handleSaveMockReply = (
    emailId: string,
    body: string,
    markAsDone: boolean
  ) => {
    setEmails((prev) =>
      prev.map((item) => {
        if (item.id !== emailId) return item;
        const nextReplies = [
          ...(item.mockReplies ?? []),
          {
            id: `mr-${Date.now()}`,
            body,
            sentAt: 'Just now (mock)',
          },
        ];
        return {
          ...item,
          mockReplies: nextReplies,
          actionStatus: markAsDone ? 'awaiting_response' : item.actionStatus,
          isDone: markAsDone ? true : item.isDone,
        };
      })
    );
    showToast('Mock reply saved locally — no email was sent');
  };

  const handleToggleCategory = (category: DashboardCategory, open: boolean) => {
    setOpenCategories((prev) => ({ ...prev, [category]: open }));
  };

  const allCategoriesOpen = CATEGORY_ORDER.every((cat) => openCategories[cat]);

  const handleToggleAllCategories = () => {
    const nextValue = !allCategoriesOpen;
    setOpenCategories({
      important_updates: nextValue,
      useful_opportunities: nextValue,
      needs_review: nextValue,
      promotions: nextValue,
      routine_low_priority: nextValue,
      spam_suspicious: nextValue,
    });
  };

  const handleConnectGmail = () => {
    if (!authStatus.credentials_configured) {
      setAuthError(
        'Google OAuth credentials are not configured on the backend yet.'
      );
      return;
    }
    window.location.href = `${API_BASE}/api/auth/google`;
  };

  const handleResetMockData = async () => {
    try {
      const data = await fetchEmails();

      setEmails(data.emails);
      setEmailSource(data.source);
      setFilters(DEFAULT_FILTERS);
      setOpenCategories(getDefaultCategoryOpenState());

      showToast('Inbox reloaded from backend');
    } catch (error) {
      console.error('Failed to reload emails:', error);
      showToast('Could not reload inbox from backend');
    }
  };

  return (
    <div className="sf-app">
      <Header
        search={filters.search}
        onSearchChange={(search) => setFilters((prev) => ({ ...prev, search }))}
        onOpenSettings={() => setSettingsOpen(true)}
        isGmailConnected={authStatus.connected}
        emailSource={emailSource}
        onConnectGmail={handleConnectGmail}
      />

      <main className="sf-main">
        {authError && (
          <div className="sf-auth-banner" role="alert">
            <span>{authError}</span>
            <button
              type="button"
              className="sf-btn sf-btn-ghost"
              onClick={() => setAuthError(null)}
            >
              Dismiss
            </button>
          </div>
        )}
        <AttentionSummary
          counts={attentionCounts}
          activeQuick={filters.quickAttention}
          onSelectQuick={(quickAttention) =>
            setFilters((prev) => ({ ...prev, quickAttention }))
          }
        />

        <FilterBar
          filters={filters}
          onChange={setFilters}
          onReset={() => setFilters(DEFAULT_FILTERS)}
          totalCount={emails.length}
          visibleCount={filteredEmails.length}
        />

        <PriorityInbox
          emails={priorityEmails}
          onOpen={(email) => setSelectedEmailId(email.id)}
          onReply={(email) => setReplyEmailId(email.id)}
          onToggleDone={handleToggleDone}
        />

        <section className="sf-categories-wrapper" aria-labelledby="categories-heading">
          <div className="sf-categories-header">
            <div>
              <h2 id="categories-heading" className="sf-section-title">
                Categorized Inbox
              </h2>
              <p className="sf-section-subtitle">
                Collapsible AI-grouped sections across your simulated inbox
              </p>
            </div>

            <button
              type="button"
              className="sf-btn sf-btn-ghost"
              onClick={handleToggleAllCategories}
              aria-expanded={allCategoriesOpen}
            >
              {allCategoriesOpen ? 'Collapse all' : 'Expand all'}
            </button>
          </div>

          <div className="sf-categories-stack">
            {CATEGORY_ORDER.map((category) => (
              <CategorySection
                key={category}
                category={category}
                emails={emailsByCategory[category]}
                isOpen={openCategories[category]}
                onToggle={handleToggleCategory}
                onOpenEmail={(email) => setSelectedEmailId(email.id)}
                onReplyEmail={(email) => setReplyEmailId(email.id)}
                onToggleDone={handleToggleDone}
              />
            ))}
          </div>
        </section>
      </main>

      <EmailDetailModal
        email={selectedEmail}
        onClose={() => setSelectedEmailId(null)}
        onReply={(email) => setReplyEmailId(email.id)}
        onToggleDone={handleToggleDone}
      />

      <ReplyComposerModal
        email={replyEmail}
        onClose={() => setReplyEmailId(null)}
        onSaveMockReply={handleSaveMockReply}
      />

      <SettingsModal
        isOpen={settingsOpen}
        preferences={preferences}
        onUpdatePreferences={setPreferences}
        onResetMockData={handleResetMockData}
        onClose={() => setSettingsOpen(false)}
      />

      {toastMessage && (
        <div className="sf-toast" role="status" aria-live="polite">
          {toastMessage}
        </div>
      )}
    </div>
  );
}

export default App;
