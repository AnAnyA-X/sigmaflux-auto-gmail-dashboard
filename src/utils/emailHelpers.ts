import type {
  ActionStatus,
  DashboardCategory,
  EmailItem,
  EmailType,
  FilterState,
  PriorityLevel,
} from '../types/email';

export const CATEGORY_META: Record<
  DashboardCategory,
  { label: string; description: string; defaultOpen: boolean }
> = {
  important_updates: {
    label: 'Important Updates',
    description: 'Key operational, investor, customer, and account notices',
    defaultOpen: true,
  },
  useful_opportunities: {
    label: 'Useful / Opportunities',
    description: 'Speaking invites, referrals, credits, and strategic intros',
    defaultOpen: true,
  },
  needs_review: {
    label: 'Needs Review',
    description: 'Uncertain AI classifications that need human confirmation',
    defaultOpen: true,
  },
  promotions: {
    label: 'Promotions',
    description: 'Product offers, trials, discounts, and marketing campaigns',
    defaultOpen: false,
  },
  routine_low_priority: {
    label: 'Routine / Low Priority',
    description: 'Automated receipts, CI notifications, and calendar RSVPs',
    defaultOpen: false,
  },
  spam_suspicious: {
    label: 'Spam / Suspicious',
    description: 'Potential phishing, lookalike domains, and cold solicitations',
    defaultOpen: false,
  },
};

export const CATEGORY_ORDER: DashboardCategory[] = [
  'important_updates',
  'useful_opportunities',
  'needs_review',
  'promotions',
  'routine_low_priority',
  'spam_suspicious',
];

export const ACTION_STATUS_LABELS: Record<ActionStatus, string> = {
  reply_needed: 'Reply needed',
  action_needed: 'Action needed',
  awaiting_response: 'Awaiting response',
  no_action_needed: 'No action needed',
};

export const PRIORITY_LABELS: Record<PriorityLevel, string> = {
  urgent: 'Urgent',
  normal: 'Normal',
  low: 'Low',
};

export const EMAIL_TYPE_LABELS: Record<EmailType, string> = {
  important_information: 'Important information',
  useful_opportunities: 'Useful / Opportunities',
  promotions: 'Promotions',
  routine: 'Routine',
  spam_suspicious: 'Spam / Suspicious',
};

export interface AttentionCounts {
  urgent: number;
  actionNeeded: number;
  important: number;
  needsReview: number;
}

export function computeAttentionCounts(emails: EmailItem[]): AttentionCounts {
  const active = emails.filter((e) => !e.isDone);
  return {
    urgent: active.filter((e) => e.priority === 'urgent').length,
    actionNeeded: active.filter(
      (e) => e.actionStatus === 'reply_needed' || e.actionStatus === 'action_needed'
    ).length,
    important: active.filter((e) => e.emailType === 'important_information').length,
    needsReview: active.filter((e) => e.category === 'needs_review' || e.isUncertain).length,
  };
}

export function filterEmails(
  emails: EmailItem[],
  filters: FilterState,
  showCompleted: boolean
): EmailItem[] {
  const q = filters.search.trim().toLowerCase();
  const senderQ = filters.sender.trim().toLowerCase();
  const subjectQ = filters.subject.trim().toLowerCase();

  return emails.filter((email) => {
    if (!showCompleted && email.isDone) return false;

    if (q) {
      const hay = [
        email.senderName,
        email.senderEmail,
        email.subject,
        email.snippet,
        email.classificationReason,
      ]
        .join(' ')
        .toLowerCase();
      if (!hay.includes(q)) return false;
    }

    if (senderQ) {
      const senderHay = `${email.senderName} ${email.senderEmail}`.toLowerCase();
      if (!senderHay.includes(senderQ)) return false;
    }

    if (subjectQ && !email.subject.toLowerCase().includes(subjectQ)) {
      return false;
    }

    if (filters.category !== 'all' && email.category !== filters.category) {
      return false;
    }

    if (filters.priority !== 'all' && email.priority !== filters.priority) {
      return false;
    }

    if (filters.actionStatus !== 'all' && email.actionStatus !== filters.actionStatus) {
      return false;
    }

    if (filters.date !== 'all' && email.dateGroup !== filters.date) {
      return false;
    }

    if (filters.quickAttention === 'urgent' && email.priority !== 'urgent') {
      return false;
    }
    if (
      filters.quickAttention === 'action_needed' &&
      email.actionStatus !== 'reply_needed' &&
      email.actionStatus !== 'action_needed'
    ) {
      return false;
    }
    if (
      filters.quickAttention === 'important' &&
      email.emailType !== 'important_information'
    ) {
      return false;
    }
    if (
      filters.quickAttention === 'needs_review' &&
      email.category !== 'needs_review' &&
      !email.isUncertain
    ) {
      return false;
    }

    return true;
  });
}

export function getInitials(name: string): string {
  const parts = name.trim().split(/\s+/);
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
  return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
}
