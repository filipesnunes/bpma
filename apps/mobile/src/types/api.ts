export type Role = 'operator' | 'supervisor' | 'quality' | 'admin';

export interface AuthTokens {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface UserMe {
  id: number;
  name: string;
  email: string;
  role: Role;
}

export type FieldType =
  | 'text'
  | 'textarea'
  | 'number'
  | 'date'
  | 'time'
  | 'datetime'
  | 'boolean'
  | 'select'
  | 'checklist';

export interface TemplateSummary {
  id: number;
  key: string;
  name: string;
  frequency: 'daily' | 'weekly' | 'on_receiving' | 'per_operation';
  is_active: boolean;
}

export interface TemplateField {
  id: number;
  key: string;
  label: string;
  field_type: FieldType;
  required: boolean;
  is_critical: boolean;
  options_json?: any;
  validation_json?: Record<string, unknown>;
  order_index: number;
}

export interface TemplateDetail extends TemplateSummary {
  description?: string | null;
  sector_id?: number | null;
  fields: TemplateField[];
}

export interface DashboardHome {
  date: string;
  pending_by_template: Array<{
    template_id: number;
    template_name: string;
    missing_runs: number;
  }>;
  nonconformity_alerts: Array<{
    type: string;
    message: string;
    reference_id?: number | null;
  }>;
  overdue_items: Array<{
    type: string;
    message: string;
    days_overdue: number;
  }>;
}

export interface RunItemInput {
  field_id?: number;
  field_key: string;
  value_json: any;
  is_nonconformity?: boolean;
  note?: string;
}

export interface RunRecord {
  id: number;
  template_id: number;
  executed_by_id: number;
  run_date: string;
  shift?: 'manha' | 'tarde' | 'madrugada' | null;
  status: 'completed' | 'pending';
  corrective_action_summary?: string | null;
  has_nonconformity: boolean;
  submitted_at: string;
  items: Array<{
    id: number;
    field_key: string;
    value_json: any;
    is_nonconformity: boolean;
    note?: string | null;
  }>;
}

export interface RunCreateResponse {
  run: RunRecord;
  opened_nonconformity_id?: number | null;
  issues: Array<{
    field_key: string;
    message: string;
    critical: boolean;
  }>;
}

export interface NonConformity {
  id: number;
  template_id?: number | null;
  run_id?: number | null;
  sector_id?: number | null;
  description: string;
  corrective_action?: string | null;
  status: 'open' | 'in_progress' | 'closed';
  severity: 'low' | 'medium' | 'high' | 'critical';
  responsible_user_id?: number | null;
  due_date?: string | null;
  opened_by_id?: number | null;
  closed_at?: string | null;
  created_at: string;
}

export interface NonConformityList {
  items: NonConformity[];
}
