import type { ApplicationSource, ContactRole, PipelineStage, RejectionReason, WorkMode } from "./config/crmSchema";

export interface Application {
  id: string;
  company_id: string;
  job_title: string;
  job_url: string | null;
  salary_range: string | null;
  work_mode: WorkMode;
  visa_sponsorship: boolean;
  gtm_tech_stack: string | null;
  last_contacted_at: string | null;
  stage: PipelineStage;
  // Added in migration 20261216150000; optional so older rows and selects still type-check.
  source?: ApplicationSource | null;
  rejection_reason?: RejectionReason | null;
  stage_entered_at?: string;
  applied_at?: string | null;
  created_at: string;
  companyName: string;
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
  do_not_contact?: boolean;
  source_note?: string | null;
  companyName: string;
}

