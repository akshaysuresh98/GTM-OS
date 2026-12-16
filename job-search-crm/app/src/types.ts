import type { ContactRole, PipelineStage, WorkMode } from "./config/crmSchema";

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
  companyName: string;
}

