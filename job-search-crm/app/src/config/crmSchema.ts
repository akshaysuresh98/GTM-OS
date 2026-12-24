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

// "Not stated" and "Not available" are different answers. Keep them apart.
export const visaStatuses = ["Not stated", "Available", "Not available", "Not needed"] as const;
export type VisaStatus = (typeof visaStatuses)[number];

export const draftStatuses = ["Draft", "Approved", "Sent"] as const;
export type DraftStatus = (typeof draftStatuses)[number];

export const priorities = ["low", "medium", "high"] as const;
export type Priority = (typeof priorities)[number];

export const activityTypes = ["note", "email", "call", "interview"] as const;
export type ActivityType = (typeof activityTypes)[number];

// Same rule as the job_search_quiet_applications view and jobcrm.py: more than seven days.
export const QUIET_DAYS = 7;

export const contactRoles = ["Recruiter", "Hiring Manager", "Referral"] as const;
export type ContactRole = (typeof contactRoles)[number];

export const applicationFields = [
  { name: "job_title", label: "Job title", type: "text" },
  { name: "job_url", label: "Job posting", type: "url" },
  { name: "salary_range", label: "Salary range", type: "text" },
  { name: "work_mode", label: "Work mode", type: "select", options: workModes },
  { name: "visa_status", label: "Visa", type: "select", options: visaStatuses },
  { name: "gtm_tech_stack", label: "GTM tech stack", type: "text" },
  { name: "last_contacted_at", label: "Last contacted", type: "datetime-local" },
  { name: "source", label: "Source", type: "select", options: applicationSources },
  { name: "rejection_reason", label: "Rejection reason", type: "select", options: rejectionReasons },
  { name: "posted_on", label: "Posted", type: "date" },
  { name: "last_seen_open", label: "Ad last seen open", type: "date" },
  { name: "form_only", label: "Ad says: use the form only", type: "boolean" },
  { name: "notes", label: "Notes", type: "textarea" },
] as const;

