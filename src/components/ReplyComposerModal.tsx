import { useEffect, useRef, useState } from 'react';
import { Send, Sparkles, X } from 'lucide-react';
import type { EmailItem } from '../types/email';

interface ReplyComposerModalProps {
  email: EmailItem | null;
  onClose: () => void;
  onSaveMockReply: (emailId: string, body: string, markAsDone: boolean) => void;
}

export function ReplyComposerModal({
  email,
  onClose,
  onSaveMockReply,
}: ReplyComposerModalProps) {
  const dialogRef = useRef<HTMLDialogElement>(null);
  const [replyText, setReplyText] = useState('');
  const [markAsDone, setMarkAsDone] = useState(true);

  useEffect(() => {
    const dialog = dialogRef.current;
    if (!dialog) return;

    if (email) {
      setReplyText('');
      setMarkAsDone(true);
      if (!dialog.open) dialog.showModal();
    } else if (dialog.open) {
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
    return () => dialog.removeEventListener('close', handleClose);
  }, [onClose]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!email || !replyText.trim()) return;
    onSaveMockReply(email.id, replyText.trim(), markAsDone);
    dialogRef.current?.close();
  };

  return (
    <dialog
      ref={dialogRef}
      className="sf-dialog sf-reply-dialog"
      aria-labelledby="reply-modal-title"
    >
      {email && (
        <form className="sf-dialog-shell" onSubmit={handleSubmit}>
          <div className="sf-dialog-header">
            <div className="sf-dialog-title-wrap">
              <span className="sf-dialog-eyebrow">Mock Reply Composer · Not Connected</span>
              <h1 id="reply-modal-title" className="sf-dialog-title">
                Re: {email.subject}
              </h1>
            </div>
            <button
              type="button"
              className="sf-icon-btn"
              onClick={() => dialogRef.current?.close()}
              aria-label="Close reply composer"
            >
              <X size={18} />
            </button>
          </div>

          <div className="sf-reply-to">
            <span className="sf-reply-to-label">To:</span>
            <span>
              {email.senderName} &lt;{email.senderEmail}&gt;
            </span>
          </div>

          {email.suggestedReplies && email.suggestedReplies.length > 0 && (
            <div className="sf-suggested-wrap">
              <div className="sf-suggested-label">
                <Sparkles size={13} aria-hidden="true" />
                <span>Suggested quick replies (mock):</span>
              </div>
              <div className="sf-suggested-list">
                {email.suggestedReplies.map((suggestion, idx) => (
                  <button
                    key={idx}
                    type="button"
                    className="sf-suggested-chip"
                    onClick={() => setReplyText(suggestion)}
                  >
                    {suggestion}
                  </button>
                ))}
              </div>
            </div>
          )}

          <label className="sf-reply-field-label" htmlFor="mock-reply-textarea">
            Message
          </label>
          <textarea
            id="mock-reply-textarea"
            className="sf-reply-textarea"
            rows={6}
            placeholder="Write a mock reply... (Stored locally in UI state only; no email will be sent)"
            value={replyText}
            onChange={(e) => setReplyText(e.target.value)}
            autoFocus
            required
          />

          <label className="sf-checkbox-row">
            <input
              type="checkbox"
              checked={markAsDone}
              onChange={(e) => setMarkAsDone(e.target.checked)}
            />
            <span>Mark email as done in frontend state after saving</span>
          </label>

          <div className="sf-dialog-footer">
            <button
              type="submit"
              className="sf-btn sf-btn-primary"
              disabled={!replyText.trim()}
            >
              <Send size={15} />
              <span>Save Mock Reply</span>
            </button>
            <button
              type="button"
              className="sf-btn sf-btn-ghost"
              onClick={() => dialogRef.current?.close()}
            >
              Cancel
            </button>
          </div>
        </form>
      )}
    </dialog>
  );
}
