// One set of actions, two places to keep the records: your own Supabase project, or CSV files on this
// computer through `jobsearch.py serve`. The screens never know which.
import type { ActivityType, ContactRole } from "../config/crmSchema";
import type { Activity, Application, Company, Contact, Records, StageChange, Task } from "../types";
import { supabase } from "./supabase";

export type RolePatch = Partial<Omit<Application, "id" | "companyName" | "company_id" | "priority">>;
export interface NewRole extends RolePatch { company: string; website?: string; job_title: string }
export interface NewContact { company: string; name: string; role: ContactRole; email?: string; linkedin_url?: string; source_note?: string }

export interface Store {
  kind: "local" | "supabase";
  load(): Promise<Records>;
  addRole(role: NewRole): Promise<void>;
  saveRole(id: string, patch: RolePatch): Promise<void>;
  approveDraft(id: string): Promise<void>;
  saveCompany(id: string, patch: Partial<Omit<Company, "id">>): Promise<void>;
  addContact(contact: NewContact): Promise<void>;
  saveContact(id: string, patch: Partial<Omit<Contact, "id" | "companyName">>): Promise<void>;
  addActivity(roleId: string, type: ActivityType, body: string): Promise<void>;
  addTask(roleId: string, title: string, dueAt: string): Promise<void>;
  completeTask(id: string): Promise<void>;
}

const yes = (v: unknown) => v === true || v === "true" || v === "yes" || v === "1";
const none = (v: unknown) => (v === "" || v === undefined ? null : v);

/** CSV cells are all text. Give the screens the same types the database gives. */
function shape(raw: Record<string, any[]>): Records {
  const clean = (r: any) => Object.fromEntries(Object.entries(r).map(([k, v]) => [k, none(v)])) as any;
  const companies: Company[] = raw.companies.map(clean).map((c) => ({ ...c, priority: c.priority ?? "medium", employees: c.employees == null ? null : Number(c.employees) }));
  const company = new Map(companies.map((c) => [c.id, c]));
  const named = (r: any) => ({ ...r, companyName: company.get(r.company_id)?.name ?? "Company", priority: company.get(r.company_id)?.priority ?? "medium" });
  return {
    companies: companies.sort((a, b) => a.name.localeCompare(b.name)),
    contacts: raw.contacts.map(clean).map(named).map((c) => ({ ...c, do_not_contact: yes(c.do_not_contact) })) as Contact[],
    applications: raw.applications.map(clean).map(named).map((a) => ({ ...a, visa_status: a.visa_status ?? "Not stated", form_only: yes(a.form_only), fit_score: a.fit_score == null ? null : Number(a.fit_score) })) as Application[],
    tasks: raw.tasks.map(clean).map((t) => ({ ...t, automated: yes(t.automated) })).sort((a, b) => String(a.due_at).localeCompare(String(b.due_at))) as Task[],
    activity: raw.activity_log.map(clean) as Activity[],
    history: raw.application_stage_history.map(clean) as StageChange[],
  };
}

async function call(path: string, body?: unknown) {
  const res = await fetch(`/api/${path}`, body === undefined ? {} : { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error ?? "That didn't save.");
  return data;
}

const local: Store = {
  kind: "local",
  load: async () => shape(await call("all")),
  addRole: (role) => call("role", role),
  saveRole: (id, patch) => call("role", { ...patch, id }),
  approveDraft: (id) => call("draft", { id }),
  saveCompany: (id, patch) => call("company", { ...patch, id }),
  addContact: (contact) => call("contact", contact),
  saveContact: (id, patch) => call("contact", { ...patch, id }),
  addActivity: (id, activity_type, body) => call("activity", { id, activity_type, body }),
  addTask: (application_id, title, due_at) => call("task", { application_id, title, due_at }),
  completeTask: (id) => call("task", { id, done: true }),
};

const TABLES = ["companies", "contacts", "applications", "tasks", "activity_log", "application_stage_history"] as const;

function remote(): Store {
  const db = supabase!;
  const ok = ({ error }: { error: { message: string; code?: string } | null }) => {
    if (error) throw new Error(error.code === "23505" ? "That's already in your CRM." : error.message);
  };
  // Escape % and _ so a company called "100%" can't match others.
  async function companyId(name: string, website = "") {
    const found = await db.from("companies").select("id").ilike("name", name.trim().replace(/[\\%_]/g, "\\$&")).limit(1);
    ok(found);
    if (found.data?.[0]) return found.data[0].id as string;
    const made = await db.from("companies").insert({ name: name.trim(), website: website || null }).select("id").single();
    ok(made);
    return made.data!.id as string;
  }
  const blank = (patch: object) => Object.fromEntries(Object.entries(patch).map(([k, v]) => [k, none(v)]));
  return {
    kind: "supabase",
    async load() {
      const all = await Promise.all(TABLES.map((t) => db.from(t).select("*")));
      all.forEach(ok);
      return shape(Object.fromEntries(TABLES.map((t, i) => [t, all[i].data ?? []])));
    },
    async addRole({ company, website, ...role }) {
      const company_id = await companyId(company, website);
      const same = await db.from("applications").select("id").eq("company_id", company_id).ilike("job_title", role.job_title.trim().replace(/[\\%_]/g, "\\$&")).limit(1);
      ok(same);
      if (same.data?.length) throw new Error("That role is already on your board.");
      ok(await db.from("applications").insert({ ...blank(role), visa_status: role.visa_status ?? "Not stated", form_only: role.form_only ?? false, company_id }));
    },
    saveRole: async (id, patch) => ok(await db.from("applications").update(blank(patch)).eq("id", id)),
    approveDraft: async (id) => ok(await db.from("applications").update({ draft_status: "Approved" }).eq("id", id)),
    saveCompany: async (id, patch) => ok(await db.from("companies").update(blank(patch)).eq("id", id)),
    addContact: async ({ company, ...c }) => ok(await db.from("contacts").insert({ ...blank(c), company_id: await companyId(company) })),
    saveContact: async (id, patch) => ok(await db.from("contacts").update(blank(patch)).eq("id", id)),
    addActivity: async (application_id, activity_type, body) => ok(await db.from("activity_log").insert({ application_id, activity_type, body })),
    addTask: async (application_id, title, due_at) => ok(await db.from("tasks").insert({ application_id, title, due_at })),
    completeTask: async (id) => ok(await db.from("tasks").update({ completed_at: new Date().toISOString() }).eq("id", id)),
  };
}

/** Supabase when its two settings are there, else the local server, else nothing yet. */
export async function openStore(): Promise<Store | null> {
  if (supabase) return remote();
  try {
    const res = await fetch("/api/all");
    return res.ok && res.headers.get("content-type")?.includes("json") ? local : null;
  } catch {
    return null;
  }
}
