export type ActionStatus =
  | 'reply_needed'
  | 'action_needed'
  | 'no_action_needed'
  | 'awaiting_response';

export type PriorityLevel = 'urgent' | 'normal' | 'low';

export type EmailType =
  | 'important_information'
  | 'useful_opportunities'
  | 'promotions'
  | 'routine'
  | 'spam_suspicious';

export type DashboardCategory =
  | 'important_updates'
  | 'useful_opportunities'
  | 'promotions'
  | 'routine_low_priority'
  | 'spam_suspicious'
  | 'needs_review';

export type DateFilter = 'all' | 'today' | 'yesterday' | 'this_week' | 'earlier';

export interface MockReply {
  id: string;
  body: string;
  sentAt: string;
}

export interface EmailItem {
  id: string;
  senderName: string;
  senderEmail: string;
  senderRole?: string;
  avatarColor: string;
  subject: string;
  snippet: string;
  body: string[];
  timestamp: string;
  dateGroup: Exclude<DateFilter, 'all'>;
  priority: PriorityLevel;
  actionStatus: ActionStatus;
  emailType: EmailType;
  category: DashboardCategory;
  classificationReason: string;
  /** Present on uncertain classifications, especially in Needs Review */
  confidenceScore?: number;
  isUncertain?: boolean;
  isPriorityInbox: boolean;
  isDone: boolean;
  suggestedReplies?: string[];
  mockReplies?: MockReply[];
}

export interface FilterState {
  search: string;
  sender: string;
  subject: string;
  category: DashboardCategory | 'all';
  priority: PriorityLevel | 'all';
  actionStatus: ActionStatus | 'all';
  date: DateFilter;
  quickAttention: 'none' | 'urgent' | 'action_needed' | 'important' | 'needs_review';
}

export interface DashboardPreferences {
  showCompleted: boolean;
  collapseLowPriorityByDefault: boolean;
}
