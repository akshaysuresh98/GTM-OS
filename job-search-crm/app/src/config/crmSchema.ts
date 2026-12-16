export const pipelineStages = [
  "Target Company",
  "Referral Requested",
  "Applied",
  "Recruiter Screen",
  "Hiring Manager",
  "GTME Take-Home",
  "Final Round",
  "Offer",
  "Rejected",
] as const;

export type PipelineStage = (typeof pipelineStages)[number];

export const workModes = ["Remote", "Hybrid", "Onsite"] as const;
export type WorkMode = (typeof workModes)[number];

export const contactRoles = ["Recruiter", "Hiring Manager", "Referral"] as const;
export type ContactRole = (typeof contactRoles)[number];

export const applicationFields = [
  { name: "job_title", label: "Job title", type: "text" },
  { name: "job_url", label: "Job posting", type: "url" },
  { name: "salary_range", label: "Salary range", type: "text" },
  { name: "work_mode", label: "Work mode", type: "select", options: workModes },
  { name: "visa_sponsorship", label: "Visa sponsorship", type: "boolean" },
  { name: "gtm_tech_stack", label: "GTM tech stack", type: "text" },
  { name: "last_contacted_at", label: "Last contacted", type: "datetime-local" },
] as const;

