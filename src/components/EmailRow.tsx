import { Check, Eye, Reply, RotateCcw } from 'lucide-react';
import type { EmailItem } from '../types/email';
import {
  ACTION_STATUS_LABELS,
  PRIORITY_LABELS,
  getInitials,
} from '../utils/emailHelpers';

interface EmailRowProps {
  email: EmailItem;
  showClassificationReason?: boolean;
  onOpen: (email: EmailItem) => void;
  onReply: (email: EmailItem) => void;
  onToggleDone: (id: string) => void;
}

export function EmailRow({
  email,
  showClassificationReason = true,
  onOpen,
  onReply,
  onToggleDone,
}: EmailRowProps) {
  return (
    <article className={`sf-email-row ${email.isDone ? 'is-done' : ''}`}>
      <div className="sf-email-main" onClick={() => onOpen(email)}>
        <div
          className="sf-avatar"
          style={{ backgroundColor: email.avatarColor }}
          aria-hidden="true"
        >
          {getInitials(email.senderName)}
        </div>

        <div className="sf-email-content">
          <div className="sf-email-top">
            <div className="sf-sender-group">
              <span className="sf-sender-name">{email.senderName}</span>
              <span className="sf-sender-email">{email.senderEmail}</span>
            </div>
            <span className="sf-timestamp">{email.timestamp}</span>
          </div>

          <div className="sf-subject-line">
            <h3 className="sf-subject">{email.subject}</h3>
            <div className="sf-badges">
              <span className={`sf-badge sf-priority-${email.priority}`}>
                {PRIORITY_LABELS[email.priority]}
              </span>
              <span className={`sf-badge sf-action-${email.actionStatus}`}>
                {ACTION_STATUS_LABELS[email.actionStatus]}
              </span>
              {email.confidenceScore !== undefined && (
                <span className="sf-badge sf-confidence">
                  {email.confidenceScore}% confidence
                </span>
              )}
              {email.isDone && <span className="sf-badge sf-done-badge">Done</span>}
            </div>
          </div>

          <p className="sf-snippet">{email.snippet}</p>

          {showClassificationReason && (
            <p className="sf-reason">
              <span className="sf-reason-label">AI reason:</span>{' '}
              {email.classificationReason}
            </p>
          )}
        </div>
      </div>

      <div className="sf-row-actions">
        <button
          type="button"
          className="sf-btn sf-btn-ghost"
          onClick={() => onOpen(email)}
          title="Open email details"
        >
          <Eye size={14} />
          <span>Open</span>
        </button>

        <button
          type="button"
          className="sf-btn sf-btn-ghost"
          onClick={() => onReply(email)}
          title="Compose mock reply"
        >
          <Reply size={14} />
          <span>Reply</span>
        </button>

        <button
          type="button"
          className={`sf-btn ${email.isDone ? 'sf-btn-subtle' : 'sf-btn-done'}`}
          onClick={() => onToggleDone(email.id)}
          title={email.isDone ? 'Reopen task' : 'Mark done (frontend only)'}
        >
          {email.isDone ? <RotateCcw size={14} /> : <Check size={14} />}
          <span>{email.isDone ? 'Reopen' : 'Mark done'}</span>
        </button>
      </div>
    </article>
  );
}
