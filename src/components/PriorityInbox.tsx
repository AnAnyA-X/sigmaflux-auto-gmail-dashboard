import { Inbox } from 'lucide-react';
import type { EmailItem } from '../types/email';
import { EmailRow } from './EmailRow';

interface PriorityInboxProps {
  emails: EmailItem[];
  onOpen: (email: EmailItem) => void;
  onReply: (email: EmailItem) => void;
  onToggleDone: (id: string) => void;
}

export function PriorityInbox({
  emails,
  onOpen,
  onReply,
  onToggleDone,
}: PriorityInboxProps) {
  return (
    <section className="sf-section sf-priority-section" aria-labelledby="priority-heading">
      <div className="sf-section-header">
        <div className="sf-section-title-group">
          <Inbox size={18} className="sf-section-icon" aria-hidden="true" />
          <div>
            <h2 id="priority-heading" className="sf-section-title">
              Priority Inbox
            </h2>
            <p className="sf-section-subtitle">
              Emails requiring timely replies, decisions, or active follow-up
            </p>
          </div>
        </div>
        <span className="sf-count-pill">{emails.length}</span>
      </div>

      {emails.length === 0 ? (
        <div className="sf-empty-state">
          No priority emails match your current search or filters.
        </div>
      ) : (
        <div className="sf-email-list">
          {emails.map((email) => (
            <EmailRow
              key={email.id}
              email={email}
              showClassificationReason={true}
              onOpen={onOpen}
              onReply={onReply}
              onToggleDone={onToggleDone}
            />
          ))}
        </div>
      )}
    </section>
  );
}
