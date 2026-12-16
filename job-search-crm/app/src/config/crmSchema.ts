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

// Where an application came from. Lets the funnel compare referrals with cold applications.
export const applicationSources = [
  "Referral",
  "Hiring Manager Outreach",
  "Recruiter Inbound",
  "Cold Apply",
  "Job Board",
  "Network",
  "Other",
] as const;
export type ApplicationSource = (typeof applicationSources)[number];

// Why an application closed. Set it when the stage moves to Rejected.
export const rejectionReasons = [
  "No Response",
  "Rejected After Application",
  "Rejected After Interview",
  "Role Closed",
  "Withdrew",
  "Offer Declined",
  "Other",
] as const;
export type RejectionReason = (typeof rejectionReasons)[number];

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
  { name: "source", label: "Source", type: "select", options: applicationSources },
  { name: "rejection_reason", label: "Rejection reason", type: "select", options: rejectionReasons },
] as const;

