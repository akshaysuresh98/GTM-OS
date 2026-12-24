import { useEffect, useState, type FormEvent } from "react";
import { Check, ExternalLink, Plus } from "lucide-react";
import { activityTypes, applicationSources, contactRoles, pipelineStages, priorities, rejectionReasons, visaStatuses, workModes, type ActivityType, type ApplicationSource, type ContactRole, type PipelineStage, type Priority, type RejectionReason } from "./config/crmSchema";
import { dateLabel, localDay } from "./lib/dates";
import type { NewContact, RolePatch, Store } from "./lib/store";
import type { Application, Records } from "./types";

/** Everything about one role: facts, draft, people, what happened and what's next. */
export function RolePage({ role, records, store, run }: { role: Application; records: Records; store: Store; run: (work: () => Promise<void>, done?: string) => Promise<boolean> }) {
  const [draft, setDraft] = useState(role.draft ?? "");
  const [closing, setClosing] = useState(false);
  useEffect(() => { setDraft(role.draft ?? ""); setClosing(false); }, [role.id, role.draft]);
  const people = records.contacts.filter((c) => c.company_id === role.company_id);
  const tasks = records.tasks.filter((t) => t.application_id === role.id && !t.completed_at);
  const past = [
    ...records.activity.filter((a) => a.application_id === role.id).map((a) => ({ id: a.id, when: a.happened_at, what: `${a.activity_type}: ${a.body}` })),
    ...records.history.filter((h) => h.application_id === role.id).map((h) => ({ id: h.id, when: h.changed_at, what: h.from_stage ? `${h.from_stage} to ${h.to_stage}` : `Added at ${h.to_stage}` })),
  ].sort((a, b) => b.when.localeCompare(a.when));

  function moveTo(stage: PipelineStage) {
    if (stage === "Rejected") setClosing(true);
    else void run(() => store.saveRole(role.id, { stage }), `Moved to ${stage}.`);
  }
  function saveFacts(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const f = new FormData(event.currentTarget), get = (k: string) => String(f.get(k) ?? "").trim();
    const patch: RolePatch = {
      job_title: get("job_title"), job_url: get("job_url"), salary_range: get("salary_range"), work_mode: (get("work_mode") || null) as Application["work_mode"], visa_status: get("visa_status") as Application["visa_status"],
      source: (get("source") || null) as ApplicationSource | null, gtm_tech_stack: get("gtm_tech_stack"), posted_on: get("posted_on") || null, form_only: f.get("form_only") === "on", notes: get("notes"),
    };
    void run(async () => {
      await store.saveRole(role.id, patch);
      if (get("priority") !== role.priority) await store.saveCompany(role.company_id, { priority: get("priority") as Priority });
    }, "Saved.");
  }
  function add(event: FormEvent<HTMLFormElement>, work: (get: (k: string) => string) => Promise<void>, done: string) {
    event.preventDefault();
    const form = event.currentTarget, f = new FormData(form);
    void run(() => work((k) => String(f.get(k) ?? "").trim()), done).then((saved) => { if (saved) form.reset(); });
  }

  return <div className="role-page">
    <div className="role-top">
      <label className="field">Stage<select value={closing ? "Rejected" : role.stage} onChange={(e) => moveTo(e.target.value as PipelineStage)}>{pipelineStages.map((s) => <option key={s}>{s}</option>)}</select></label>
      {closing && <label className="field">Why did it close?<select defaultValue="" onChange={(e) => void run(() => store.saveRole(role.id, { stage: "Rejected", rejection_reason: e.target.value as RejectionReason }), "Closed.")}><option value="" disabled>Choose one</option>{rejectionReasons.map((r) => <option key={r}>{r}</option>)}</select></label>}
      {role.job_url && <a className="button secondary" href={role.job_url} target="_blank" rel="noreferrer">Open the ad <ExternalLink size={14} /></a>}
      <button type="button" className="button secondary" onClick={() => void run(() => store.saveRole(role.id, { last_seen_open: localDay() }), "Marked as still open today.")}>It's still open</button>
    </div>
    {role.rejection_reason && <p>Closed: {role.rejection_reason}</p>}
    {role.fit_score != null && <p><strong>Fit {role.fit_score}.</strong> {role.fit_reason}</p>}
    {role.last_seen_open && <p className="muted">Ad last seen open {dateLabel(role.last_seen_open)}.</p>}
    {role.form_only && <p className="inline-help">The ad says to apply through the form and contact nobody. No follow-up is made.</p>}

    <section><h3>Next</h3>
      {tasks.map((t) => <div className="line" key={t.id}><span>{t.title}, due {dateLabel(t.due_at)}</span><button type="button" className="button secondary" onClick={() => void run(() => store.completeTask(t.id), "Done.")}><Check size={14} /> Done</button></div>)}
      <form className="inline-form" onSubmit={(e) => add(e, (g) => store.addTask(role.id, g("title"), g("due")), "Task added.")}><input name="title" required placeholder="What's next?" aria-label="Next step" /><input name="due" type="date" required defaultValue={localDay()} aria-label="Due" /><button className="button secondary"><Plus size={14} /> Add</button></form>
    </section>

    <section><h3>Application draft {role.draft_status && <span className="role-pill">{role.draft_status}</span>}</h3>
      <textarea rows={8} value={draft} onChange={(e) => setDraft(e.target.value)} placeholder="Write it here, or let jobsearch.py draft put it here." aria-label="Application draft" />
      <div className="line"><span className="muted">Nothing is sent from here. Changing the text takes the approval away.</span>
        <button type="button" className="button secondary" disabled={draft === (role.draft ?? "")} onClick={() => void run(() => store.saveRole(role.id, { draft }), "Draft saved.")}>Save draft</button>
        <button type="button" className="button primary" disabled={role.draft_status !== "Draft" || draft !== role.draft} onClick={() => { if (confirm("Is every word of this draft true?")) void run(() => store.approveDraft(role.id), "Approved. Now send it yourself."); }}>I read it, approve</button></div>
    </section>

    <section><h3>People at {role.companyName}</h3>
      {people.map((p) => <div className="line" key={p.id}><span><strong>{p.name}</strong>, {p.role}{p.source_note && `, found on ${p.source_note}`}{p.linkedin_url && <> <a href={p.linkedin_url} target="_blank" rel="noreferrer">Profile</a></>}</span><label className="check"><input type="checkbox" checked={p.do_not_contact} onChange={(e) => void run(() => store.saveContact(p.id, { do_not_contact: e.target.checked }))} /> Don't contact</label></div>)}
      <form className="inline-form" onSubmit={(e) => add(e, (g) => store.addContact({ company: role.companyName, name: g("name"), role: g("role") as ContactRole, linkedin_url: g("linkedin_url"), source_note: g("source_note") } satisfies NewContact), "Person added.")}>
        <input name="name" required placeholder="Name" aria-label="Name" /><select name="role" aria-label="Role">{contactRoles.map((r) => <option key={r}>{r}</option>)}</select><input name="linkedin_url" type="url" placeholder="Link" aria-label="Profile link" /><input name="source_note" placeholder="Where you found them" aria-label="Where you found them" /><button className="button secondary"><Plus size={14} /> Add</button></form>
    </section>

    <section><h3>What happened</h3>
      <form className="inline-form" onSubmit={(e) => add(e, (g) => store.addActivity(role.id, g("type") as ActivityType, g("body")), "Logged.")}><select name="type" aria-label="Kind">{activityTypes.map((t) => <option key={t}>{t}</option>)}</select><input name="body" required placeholder="They asked for a call on Tuesday" aria-label="What happened" /><button className="button secondary"><Plus size={14} /> Log</button></form>
      <ul className="history">{past.map((p) => <li key={p.id}><time>{dateLabel(p.when)}</time> {p.what}</li>)}</ul>
    </section>

    <section><h3>Facts</h3>
      <form className="record-form" onSubmit={saveFacts} key={`${role.id}-${role.priority}`}>
        <label>Job title<input name="job_title" required defaultValue={role.job_title} /></label>
        <label>Link to the ad<input name="job_url" type="url" defaultValue={role.job_url ?? ""} /></label>
        <div className="form-grid">
          <label>Work mode<select name="work_mode" defaultValue={role.work_mode ?? ""}><option value="">Not stated</option>{workModes.map((m) => <option key={m}>{m}</option>)}</select></label>
          <label>Visa<select name="visa_status" defaultValue={role.visa_status}>{visaStatuses.map((v) => <option key={v}>{v}</option>)}</select></label>
          <label>Pay<input name="salary_range" defaultValue={role.salary_range ?? ""} /></label>
          <label>Posted<input name="posted_on" type="date" defaultValue={role.posted_on ?? ""} /></label>
          <label>Way in<select name="source" defaultValue={role.source ?? ""}><option value="">Not chosen yet</option>{applicationSources.map((s) => <option key={s}>{s}</option>)}</select></label>
          <label>Company priority<select name="priority" defaultValue={role.priority}>{priorities.map((p) => <option key={p}>{p}</option>)}</select></label>
        </div>
        <label>Tools they name<input name="gtm_tech_stack" defaultValue={role.gtm_tech_stack ?? ""} /></label>
        <label>Notes<textarea name="notes" rows={3} defaultValue={role.notes ?? ""} /></label>
        <label className="check-label"><input name="form_only" type="checkbox" defaultChecked={role.form_only} /> The ad says to use the form only</label>
        <div className="form-actions"><button className="button primary">Save facts</button></div>
      </form>
    </section>
  </div>;
}
