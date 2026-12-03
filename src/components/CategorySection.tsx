import type { DashboardCategory, EmailItem } from '../types/email';
import { CATEGORY_META } from '../utils/emailHelpers';
import { EmailRow } from './EmailRow';

interface CategorySectionProps {
  category: DashboardCategory;
  emails: EmailItem[];
  isOpen: boolean;
  onToggle: (category: DashboardCategory, open: boolean) => void;
  onOpenEmail: (email: EmailItem) => void;
  onReplyEmail: (email: EmailItem) => void;
  onToggleDone: (id: string) => void;
}

export function CategorySection({
  category,
  emails,
  isOpen,
  onToggle,
  onOpenEmail,
  onReplyEmail,
  onToggleDone,
}: CategorySectionProps) {
  const meta = CATEGORY_META[category];

  return (
    <details
      className={`sf-category-details sf-cat-${category}`}
      open={isOpen}
      onToggle={(e) => {
        onToggle(category, e.currentTarget.open);
      }}
    >
      <summary className="sf-category-summary">
        <span className="sf-summary-title-row">
          <span className="sf-category-name">{meta.label}</span>
          <span className="sf-category-desc">{meta.description}</span>
        </span>
        <span className="sf-count-pill">{emails.length}</span>
      </summary>

      <div className="sf-category-body">
        {emails.length === 0 ? (
          <div className="sf-empty-state sf-empty-compact">
            No emails in {meta.label} match the current filters.
          </div>
        ) : (
          <div className="sf-email-list">
            {emails.map((email) => (
              <EmailRow
                key={email.id}
                email={email}
                showClassificationReason={category === 'needs_review'}
                onOpen={onOpenEmail}
                onReply={onReplyEmail}
                onToggleDone={onToggleDone}
              />
            ))}
          </div>
        )}
      </div>
    </details>
  );
}
