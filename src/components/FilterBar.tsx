import { RotateCcw } from 'lucide-react';
import type { FilterState } from '../types/email';
import {
  ACTION_STATUS_LABELS,
  CATEGORY_META,
  CATEGORY_ORDER,
  PRIORITY_LABELS,
} from '../utils/emailHelpers';

interface FilterBarProps {
  filters: FilterState;
  onChange: (next: FilterState) => void;
  onReset: () => void;
  totalCount: number;
  visibleCount: number;
}

export function FilterBar({
  filters,
  onChange,
  onReset,
  totalCount,
  visibleCount,
}: FilterBarProps) {
  const hasActiveFilter =
    filters.search !== '' ||
    filters.sender !== '' ||
    filters.subject !== '' ||
    filters.category !== 'all' ||
    filters.priority !== 'all' ||
    filters.actionStatus !== 'all' ||
    filters.date !== 'all' ||
    filters.quickAttention !== 'none';

  return (
    <section className="sf-filter-bar" aria-label="Email filters">
      <div className="sf-filter-grid">
        <input
          type="text"
          className="sf-filter-input"
          placeholder="Filter sender..."
          value={filters.sender}
          onChange={(e) => onChange({ ...filters, sender: e.target.value })}
          aria-label="Filter by sender"
        />

        <input
          type="text"
          className="sf-filter-input"
          placeholder="Filter subject..."
          value={filters.subject}
          onChange={(e) => onChange({ ...filters, subject: e.target.value })}
          aria-label="Filter by subject"
        />

        <select
          className="sf-filter-select"
          value={filters.category}
          onChange={(e) =>
            onChange({
              ...filters,
              category: e.target.value as FilterState['category'],
            })
          }
          aria-label="Filter by category"
        >
          <option value="all">All categories</option>
          {CATEGORY_ORDER.map((cat) => (
            <option key={cat} value={cat}>
              {CATEGORY_META[cat].label}
            </option>
          ))}
        </select>

        <select
          className="sf-filter-select"
          value={filters.priority}
          onChange={(e) =>
            onChange({
              ...filters,
              priority: e.target.value as FilterState['priority'],
            })
          }
          aria-label="Filter by priority"
        >
          <option value="all">All priorities</option>
          {(['urgent', 'normal', 'low'] as const).map((p) => (
            <option key={p} value={p}>
              {PRIORITY_LABELS[p]}
            </option>
          ))}
        </select>

        <select
          className="sf-filter-select"
          value={filters.actionStatus}
          onChange={(e) =>
            onChange({
              ...filters,
              actionStatus: e.target.value as FilterState['actionStatus'],
            })
          }
          aria-label="Filter by action status"
        >
          <option value="all">All action statuses</option>
          {(
            [
              'reply_needed',
              'action_needed',
              'awaiting_response',
              'no_action_needed',
            ] as const
          ).map((status) => (
            <option key={status} value={status}>
              {ACTION_STATUS_LABELS[status]}
            </option>
          ))}
        </select>

        <select
          className="sf-filter-select"
          value={filters.date}
          onChange={(e) =>
            onChange({
              ...filters,
              date: e.target.value as FilterState['date'],
            })
          }
          aria-label="Filter by date"
        >
          <option value="all">Any date</option>
          <option value="today">Today</option>
          <option value="yesterday">Yesterday</option>
          <option value="this_week">This week</option>
          <option value="earlier">Earlier</option>
        </select>
      </div>

      <div className="sf-filter-meta">
        <span className="sf-filter-count">
          Showing <strong>{visibleCount}</strong> of {totalCount} mock emails
        </span>
        {hasActiveFilter && (
          <button type="button" className="sf-reset-btn" onClick={onReset}>
            <RotateCcw size={13} />
            Reset filters
          </button>
        )}
      </div>
    </section>
  );
}
