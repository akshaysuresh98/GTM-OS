import type { ActivityType, ApplicationSource, ContactRole, DraftStatus, PipelineStage, Priority, RejectionReason, VisaStatus, WorkMode } from "./config/crmSchema";

export interface Company {
  id: string;
  name: string;
  website: string | null;
  industry: string | null;
  priority: Priority;
  employees: number | null;
}

export interface Application {
  id: string;
  company_id: string;
  job_title: string;
  job_url: string | null;
  salary_range: string | null;
  work_mode: WorkMode | null;
  visa_status: VisaStatus;
  gtm_tech_stack: string | null;
  last_contacted_at: string | null;
  stage: PipelineStage;
  source: ApplicationSource | null;
  rejection_reason: RejectionReason | null;
  stage_entered_at: string | null;
  applied_at: string | null;
  created_at: string;
  // Added in migration 20261224100000.
  posted_on: string | null;
  last_seen_open: string | null;
  form_only: boolean;
  fit_score: number | null;
  fit_reason: string | null;
  draft: string | null;
  draft_status: DraftStatus | null;
  notes: string | null;
  companyName: string;
  priority: Priority;
}

export interface Task {
  id: string;
  application_id: string | null;
  title: string;
  due_at: string;
  completed_at: string | null;
  automated: boolean;
}

export interface Contact {
  id: string;
  company_id: string;
  name: string;
  role: ContactRole;
  email: string | null;
  linkedin_url: string | null;
  do_not_contact: boolean;
  source_note: string | null;
  companyName: string;
}

export interface Activity {
  id: string;
  application_id: string | null;
  activity_type: ActivityType | "stage_change";
  body: string;
  happened_at: string;
}

export interface StageChange {
  id: string;
  application_id: string;
  from_stage: string | null;
  to_stage: string;
  changed_at: string;
}

export interface Records {
  companies: Company[];
  contacts: Contact[];
  applications: Application[];
  tasks: Task[];
  activity: Activity[];
  history: StageChange[];
}
