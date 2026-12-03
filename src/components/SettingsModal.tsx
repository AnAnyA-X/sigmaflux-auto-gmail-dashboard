import { useEffect, useRef } from 'react';
import { Info, RotateCcw, X } from 'lucide-react';
import type { DashboardPreferences } from '../types/email';

interface SettingsModalProps {
  isOpen: boolean;
  preferences: DashboardPreferences;
  onUpdatePreferences: (next: DashboardPreferences) => void;
  onResetMockData: () => void;
  onClose: () => void;
}

export function SettingsModal({
  isOpen,
  preferences,
  onUpdatePreferences,
  onResetMockData,
  onClose,
}: SettingsModalProps) {
  const dialogRef = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const dialog = dialogRef.current;
    if (!dialog) return;

    if (isOpen && !dialog.open) {
      dialog.showModal();
    } else if (!isOpen && dialog.open) {
      dialog.close();
    }
  }, [isOpen]);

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

  return (
    <dialog
      ref={dialogRef}
      className="sf-dialog sf-settings-dialog"
      aria-labelledby="settings-modal-title"
      {...({ closedby: 'any' } as Record<string, string>)}
    >
      <div className="sf-dialog-shell">
        <div className="sf-dialog-header">
          <div className="sf-dialog-title-wrap">
            <span className="sf-dialog-eyebrow">Sigmaflux Frontend MVP</span>
            <h1 id="settings-modal-title" className="sf-dialog-title">
              Dashboard Settings
            </h1>
          </div>
          <button
            type="button"
            className="sf-icon-btn"
            onClick={() => dialogRef.current?.close()}
            aria-label="Close settings"
          >
            <X size={18} />
          </button>
        </div>

        <div className="sf-info-banner">
          <Info size={16} aria-hidden="true" />
          <div>
            <strong>Mock Frontend State</strong>
            <p>
              Gmail API authentication and live inbox syncing are not connected in
              this MVP. All emails, classifications, and replies are simulated locally
              in browser memory.
            </p>
          </div>
        </div>

        <div className="sf-settings-group">
          <label className="sf-setting-row">
            <div>
              <div className="sf-setting-title">Show completed emails</div>
              <div className="sf-setting-desc">
                Keep items marked as done visible in Priority Inbox and category
                sections.
              </div>
            </div>
            <input
              type="checkbox"
              checked={preferences.showCompleted}
              onChange={(e) =>
                onUpdatePreferences({
                  ...preferences,
                  showCompleted: e.target.checked,
                })
              }
            />
          </label>
        </div>

        <div className="sf-dialog-footer">
          <button
            type="button"
            className="sf-btn sf-btn-subtle"
            onClick={() => {
              onResetMockData();
              dialogRef.current?.close();
            }}
          >
            <RotateCcw size={15} />
            <span>Reset Mock Inbox Data</span>
          </button>

          <button
            type="button"
            className="sf-btn sf-btn-primary"
            onClick={() => dialogRef.current?.close()}
          >
            Done
          </button>
        </div>
      </div>
    </dialog>
  );
}
