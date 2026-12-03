import { AlertCircle, CheckSquare, HelpCircle, Star } from 'lucide-react';
import type { AttentionCounts } from '../utils/emailHelpers';
import type { FilterState } from '../types/email';

interface AttentionSummaryProps {
  counts: AttentionCounts;
  activeQuick: FilterState['quickAttention'];
  onSelectQuick: (key: FilterState['quickAttention']) => void;
}

export function AttentionSummary({
  counts,
  activeQuick,
  onSelectQuick,
}: AttentionSummaryProps) {
  const items: {
    key: Exclude<FilterState['quickAttention'], 'none'>;
    label: string;
    count: number;
    tone: string;
    icon: typeof AlertCircle;
  }[] = [
    {
      key: 'urgent',
      label: 'Urgent',
      count: counts.urgent,
      tone: 'urgent',
      icon: AlertCircle,
    },
    {
      key: 'action_needed',
      label: 'Action needed',
      count: counts.actionNeeded,
      tone: 'action',
      icon: CheckSquare,
    },
    {
      key: 'important',
      label: 'Important',
      count: counts.important,
      tone: 'important',
      icon: Star,
    },
    {
      key: 'needs_review',
      label: 'Needs review',
      count: counts.needsReview,
      tone: 'review',
      icon: HelpCircle,
    },
  ];

  return (
    <section className="sf-summary" aria-label="Attention summary">
      {items.map((item) => {
        const Icon = item.icon;
        const isActive = activeQuick === item.key;
        return (
          <button
            key={item.key}
            type="button"
            className={`sf-summary-pill sf-tone-${item.tone} ${isActive ? 'is-active' : ''}`}
            onClick={() => onSelectQuick(isActive ? 'none' : item.key)}
            aria-pressed={isActive}
          >
            <span className="sf-summary-left">
              <Icon size={15} aria-hidden="true" />
              <span className="sf-summary-label">{item.label}</span>
            </span>
            <span className="sf-summary-count">{item.count}</span>
          </button>
        );
      })}
    </section>
  );
}
