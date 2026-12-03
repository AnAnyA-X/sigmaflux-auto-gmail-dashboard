import { useEffect, useRef } from 'react';
import { Check, Reply, RotateCcw, Sparkles, X } from 'lucide-react';
import type { EmailItem } from '../types/email';
import {
  ACTION_STATUS_LABELS,
  CATEGORY_META,
  EMAIL_TYPE_LABELS,
  PRIORITY_LABELS,
  getInitials,
} from '../utils/emailHelpers';

interface EmailDetailModalProps {
  email: EmailItem | null;
  onClose: () => void;
  onReply: (email: EmailItem) => void;
  onToggleDone: (id: string) => void;
}

export function EmailDetailModal({
  email,
  onClose,
  onReply,
  onToggleDone,
}: EmailDetailModalProps) {
  const dialogRef = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const dialog = dialogRef.current;
    if (!dialog) return;

    if (email && !dialog.open) {
      dialog.showModal();
    } else if (!email && dialog.open) {
      dialog.close();
    }
  }, [email]);

  useEffect(() => {
    const dialog = dialogRef.current;
    if (!dialog) return;

    const handleClose = () => {
      dialog.returnValue = '';
      onClose();
    };

    dialog.addEventListener('close', handleClose);

    // Light-dismiss fallback for browsers without closedby="any"
    if (!('closedBy' in HTMLDialogElement.prototype)) {
      let pressedOutside = false;
      const outside = (e: PointerEvent) => {
        const r = dialog.getBoundingClientRect();
        return (
          e.clientX < r.left ||
          e.clientX > r.right ||
          e.clientY < r.top ||
          e.clientY > r.bottom
        );
      };
      const onDown = (e: PointerEvent) => {
        pressedOutside = outside(e);
      };
      const onUp = (e: PointerEvent) => {
        if (pressedOutside && outside(e)) dialog.close();
      };
      dialog.addEventListener('pointerdown', onDown);
      dialog.addEventListener('pointerup', onUp);
      return () => {
        dialog.removeEventListener('close', handleClose);
        dialog.removeEventListener('pointerdown', onDown);
        dialog.removeEventListener('pointerup', onUp);
      };
    }

    return () => {
      dialog.removeEventListener('close', handleClose);
    };
  }, [onClose]);

  return (
    <dialog
      ref={dialogRef}
      className="sf-dialog sf-detail-dialog"
      aria-labelledby="detail-modal-title"
      {...({ closedby: 'any' } as Record<string, string>)}
    >
      {email && (
        <div className="sf-dialog-shell">
          <div className="sf-dialog-header">
            <div className="sf-dialog-title-wrap">
              <span className="sf-dialog-eyebrow">
                {CATEGORY_META[email.category].label} · Mock Email View
              </span>
              <h1 id="detail-modal-title" className="sf-dialog-title">
                {email.subject}
              </h1>
            </div>
            <button
              type="button"
              className="sf-icon-btn"
              onClick={() => dialogRef.current?.close()}
              aria-label="Close email details"
            >
              <X size={18} />
            </button>
          </div>

          <div className="sf-detail-sender-bar">
            <div
              className="sf-avatar sf-avatar-lg"
              style={{ backgroundColor: email.avatarColor }}
              aria-hidden="true"
            >
              {getInitials(email.senderName)}
            </div>
            <div className="sf-detail-sender-meta">
              <div className="sf-detail-sender-name">
                {email.senderName}
                {email.senderRole && (
                  <span className="sf-detail-sender-role"> · {email.senderRole}</span>
                )}
              </div>
              <div className="sf-detail-sender-email">
                {email.senderEmail} · {email.timestamp}
              </div>
            </div>
          </div>

          <div className="sf-dimensions-grid" aria-label="Classification dimensions">
            <div className="sf-dim-item">
              <span className="sf-dim-label">Action Status</span>
              <span className={`sf-badge sf-action-${email.actionStatus}`}>
                {ACTION_STATUS_LABELS[email.actionStatus]}
              </span>
            </div>
            <div className="sf-dim-item">
              <span className="sf-dim-label">Priority</span>
              <span className={`sf-badge sf-priority-${email.priority}`}>
                {PRIORITY_LABELS[email.priority]}
              </span>
            </div>
            <div className="sf-dim-item">
              <span className="sf-dim-label">Type</span>
              <span className="sf-badge sf-type-badge">
                {EMAIL_TYPE_LABELS[email.emailType]}
              </span>
            </div>
          </div>

          <div className="sf-reason-box">
            <div className="sf-reason-box-header">
              <Sparkles size={15} aria-hidden="true" />
              <span>AI Classification Reason</span>
              {email.confidenceScore !== undefined && (
                <span className="sf-badge sf-confidence">
                  {email.confidenceScore}% confidence (Uncertain)
                </span>
              )}
            </div>
            <p className="sf-reason-box-text">{email.classificationReason}</p>
          </div>

          <div className="sf-detail-body">
            {email.body.map((paragraph, idx) => (
              <p key={idx} className="sf-body-paragraph">
                {paragraph}
              </p>
            ))}
          </div>

          {email.mockReplies && email.mockReplies.length > 0 && (
            <div className="sf-mock-replies">
              <h2 className="sf-mock-replies-title">
                Local Mock Replies ({email.mockReplies.length})
              </h2>
              {email.mockReplies.map((reply) => (
                <div key={reply.id} className="sf-mock-reply-card">
                  <div className="sf-mock-reply-meta">
                    <span>You (Mock Draft Saved Locally)</span>
                    <span>{reply.sentAt}</span>
                  </div>
                  <p className="sf-mock-reply-body">{reply.body}</p>
                </div>
              ))}
            </div>
          )}

          <div className="sf-dialog-footer">
            <button
              type="button"
              className="sf-btn sf-btn-primary"
              onClick={() => {
                dialogRef.current?.close();
                onReply(email);
              }}
            >
              <Reply size={15} />
              <span>Reply (Mock)</span>
            </button>

            <button
              type="button"
              className={`sf-btn ${email.isDone ? 'sf-btn-subtle' : 'sf-btn-done'}`}
              onClick={() => onToggleDone(email.id)}
            >
              {email.isDone ? <RotateCcw size={15} /> : <Check size={15} />}
              <span>{email.isDone ? 'Reopen task' : 'Mark done'}</span>
            </button>

            <button
              type="button"
              className="sf-btn sf-btn-ghost"
              onClick={() => dialogRef.current?.close()}
            >
              Close
            </button>
          </div>
        </div>
      )}
    </dialog>
  );
}
