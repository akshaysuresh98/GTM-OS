import { useEffect, useMemo, useState, type FormEvent, type ReactNode } from "react";
import {
  ArrowUpRight,
  Briefcase,
  CalendarDays,
  Check,
  CheckSquare,
  ChevronDown,
  Download,
  Upload,
  Clock3,
  ExternalLink,
  Filter,
  LayoutDashboard,
  LayoutGrid,
  List,
  LogOut,
  MapPin,
  Plus,
  Search,
  Sparkles,
  Users,
  X,
} from "lucide-react";
import { QUIET_DAYS, contactRoles, pipelineStages, rejectionReasons, visaStatuses, workModes, type ContactRole, type PipelineStage, type RejectionReason, type VisaStatus, type WorkMode } from "./config/crmSchema";
import { parseCsv, toCsv } from "./lib/csv";
import { dateLabel, daysSince, localDay } from "./lib/dates";
import { openStore, type Store } from "./lib/store";
import { supabase } from "./lib/supabase";
import { RolePage } from "./RolePage";
import type { Application, Contact, Records, Task } from "./types";
import type { Session } from "@supabase/supabase-js";

type View = "today" | "applications" | "contacts" | "tasks";
type AppLayout = "board" | "list";

const navItems: { key: View; label: string; icon: typeof LayoutDashboard }[] = [
  { key: "today", label: "Today", icon: LayoutDashboard },
  { key: "applications", label: "Applications", icon: Briefcase },
  { key: "contacts", label: "Recruiters & Hiring Managers", icon: Users },
  { key: "tasks", label: "Tasks", icon: CheckSquare },
];

function isTerminal(stage: PipelineStage) {
  return stage === "Offer" || stage === "Rejected";
}

const EMPTY: Records = { companies: [], contacts: [], applications: [], tasks: [], activity: [], history: [] };
const lastTouch = (a: Application) => a.last_contacted_at ?? a.applied_at ?? a.stage_entered_at ?? a.created_at;
// Same columns out and in, so a file you export can be imported somewhere else.
const CSV_COLUMNS = ["company", "website", "job_title", "job_url", "stage", "source", "work_mode", "visa_status", "salary_range", "gtm_tech_stack", "posted_on", "applied_at", "last_contacted_at", "rejection_reason", "fit_score", "notes"];

function App() {
  const [session, setSession] = useState<Session | null>(null);
  const [view, setView] = useState<View>("today");
  const [layout, setLayout] = useState<AppLayout>("board");
  const [store, setStore] = useState<Store | null | undefined>(undefined);
  const [records, setRecords] = useState<Records>(EMPTY);
  const [openRole, setOpenRole] = useState<string | null>(null);
  const [closing, setClosing] = useState<string | null>(null);
  const { applications, tasks, contacts } = records;
  const [loading, setLoading] = useState(false);
  const [notice, setNotice] = useState("");
  const [search, setSearch] = useState("");
  const [workFilter, setWorkFilter] = useState("All work modes");
  const [visaFilter, setVisaFilter] = useState("Any visa");
  const [showApplicationForm, setShowApplicationForm] = useState(false);
  const [showContactForm, setShowContactForm] = useState(false);
  const [authEmail, setAuthEmail] = useState("");
  const [authPassword, setAuthPassword] = useState("");
  const [authError, setAuthError] = useState("");
  const [signUp, setSignUp] = useState(false);

  useEffect(() => { void openStore().then(setStore); }, []);

  useEffect(() => {
    if (!supabase) return;
    void supabase.auth.getSession().then(({ data }) => setSession(data.session));
    const { data } = supabase.auth.onAuthStateChange((_event, nextSession) => setSession(nextSession));
    return () => data.subscription.unsubscribe();
  }, []);

  async function refresh(quietly = false) {
    if (!store) return;
    if (!quietly) setLoading(true);
    try { setRecords(await store.load()); } catch (e) { setNotice(e instanceof Error ? e.message : "Could not load your records."); }
    setLoading(false);
  }

  const ready = Boolean(store && (store.kind === "local" || session));
  useEffect(() => { if (ready) void refresh(); }, [ready, session?.user.id]);

  /** Do one write, load again, and say what happened. Returns false when it didn't save. */
  async function run(work: () => Promise<void>, done = "") {
    try { await work(); setNotice(done); await refresh(true); return true; }
    catch (e) { setNotice(e instanceof Error ? e.message : "That didn't save."); return false; }
  }

  const openTasks = useMemo(() => tasks.filter((task) => !task.completed_at), [tasks]);
  const activeApplications = useMemo(() => applications.filter((application) => !isTerminal(application.stage)), [applications]);
  const goneQuiet = useMemo(
    () => activeApplications.filter((application) => application.stage !== "Target Company" && daysSince(lastTouch(application)) > QUIET_DAYS),
    [activeApplications],
  );
  const overdueTasks = openTasks.filter((task) => task.due_at < localDay());
  const todayTasks = openTasks.filter((task) => task.due_at === localDay());

  async function signIn(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!supabase) return;
    setAuthError("");
    const result = signUp
      ? await supabase.auth.signUp({ email: authEmail, password: authPassword })
      : await supabase.auth.signInWithPassword({ email: authEmail, password: authPassword });
    if (result.error) setAuthError(result.error.message);
    else if (signUp && !result.data.session) setAuthError("Check your inbox to confirm your account, then sign in.");
  }

  async function changeStage(id: string, stage: PipelineStage) {
    if (stage === "Rejected") setClosing(id); // ask why, so the numbers mean something later
    else await run(() => store!.saveRole(id, { stage }), `Moved to ${stage}.`);
  }

  const completeTask = (task: Task) => void run(() => store!.completeTask(task.id), "Done.");

  async function addApplication(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget), get = (key: string) => String(form.get(key) ?? "").trim();
    const saved = await run(() => store!.addRole({
      company: get("company"), website: get("website"), job_title: get("job_title"), job_url: get("job_url"), salary_range: get("salary_range"),
      work_mode: (get("work_mode") || null) as WorkMode | null, visa_status: get("visa_status") as VisaStatus, gtm_tech_stack: get("gtm_tech_stack"),
      form_only: form.get("form_only") === "on", last_seen_open: localDay(), stage: get("stage") as PipelineStage,
    }), "Application added.");
    if (saved) setShowApplicationForm(false);
  }

  async function addContact(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget), get = (key: string) => String(form.get(key) ?? "").trim();
    const saved = await run(() => store!.addContact({ company: get("company"), name: get("name"), role: get("role") as ContactRole, email: get("email"), linkedin_url: get("linkedin_url"), source_note: get("source_note") }), "Contact added.");
    if (saved) setShowContactForm(false);
  }

  function openOne(id: string) {
    setNotice("");
    setOpenRole(id);
  }

  function exportCsv() {
    const site = new Map(records.companies.map((c) => [c.id, c.website]));
    const text = toCsv(applications.map((a) => ({ ...a, company: a.companyName, website: site.get(a.company_id) })), CSV_COLUMNS);
    const link = document.createElement("a");
    link.href = URL.createObjectURL(new Blob([text], { type: "text/csv" }));
    link.download = `applications-${localDay()}.csv`;
    link.click();
    URL.revokeObjectURL(link.href);
  }

  async function importCsv(file: File) {
    const rows = parseCsv(await file.text());
    if (!rows.length || !("company" in rows[0]) || !("job_title" in rows[0])) return setNotice("The file needs the columns company and job_title.");
    const pick = <T extends string>(allowed: readonly T[], value: string | undefined) => allowed.find((x) => x === value);
    if (!confirm(`Add ${rows.length} roles? Ones that are already here are skipped.`)) return;
    let added = 0; const skipped: string[] = [];
    for (const r of rows) {
      const stage = pick(pipelineStages, r.stage) ?? "Target Company";
      try {
        await store!.addRole({ company: r.company, website: r.website, job_title: r.job_title, job_url: r.job_url, stage: stage === "Rejected" ? "Target Company" : stage, work_mode: pick(workModes, r.work_mode) ?? null, visa_status: pick(visaStatuses, r.visa_status) ?? "Not stated", salary_range: r.salary_range, gtm_tech_stack: r.gtm_tech_stack, posted_on: /^\d{4}-\d{2}-\d{2}$/.test(r.posted_on ?? "") ? r.posted_on : null, notes: r.notes });
        added++;
      } catch { skipped.push(`${r.company}, ${r.job_title}`); }
    }
    setNotice(`${added} added.${skipped.length ? ` Skipped ${skipped.length}: ${skipped.slice(0, 5).join("; ")}.` : ""}`);
    await refresh(true);
  }

  if (store === undefined) return null;
  if (!store) return <SetupScreen />;

  if (store.kind === "supabase" && !session) {
    return (
      <main className="auth-page">
        <form className="auth-card" onSubmit={signIn}>
          <div className="brand-mark"><Briefcase size={19} /></div>
          <p className="eyebrow">GTM-OS · PRIVATE WORKSPACE</p>
          <h1>{signUp ? "Create your account" : "Welcome back"}</h1>
          <p className="muted">A focused pipeline for your next GTM Engineering role.</p>
          <label>Email<input type="email" required value={authEmail} onChange={(event) => setAuthEmail(event.target.value)} /></label>
          <label>Password<input type="password" required minLength={8} value={authPassword} onChange={(event) => setAuthPassword(event.target.value)} /></label>
          {authError && <p className="error-text">{authError}</p>}
          <button className="button primary full" type="submit">{signUp ? "Create account" : "Sign in"}</button>
          <button className="text-button full" type="button" onClick={() => setSignUp(!signUp)}>
            {signUp ? "Already have an account? Sign in" : "Create your first account"}
          </button>
        </form>
      </main>
    );
  }

  const title = navItems.find((item) => item.key === view)?.label ?? "Today";
  const filteredApplications = applications.filter((application) => {
    const query = search.trim().toLowerCase();
    const matchesSearch = !query || `${application.job_title} ${application.companyName} ${application.gtm_tech_stack ?? ""}`.toLowerCase().includes(query);
    const matchesWork = workFilter === "All work modes" || application.work_mode === workFilter;
    const matchesVisa = visaFilter === "Any visa" || application.visa_status === visaFilter;
    return matchesSearch && matchesWork && matchesVisa;
  });

  const role = applications.find((application) => application.id === openRole);

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand"><div className="brand-mark"><Briefcase size={18} /></div><span>GTM-OS</span><span className="brand-tag">CAREER CRM</span></div>
        <div className="workspace-label">WORKSPACE</div>
        <nav className="side-nav" aria-label="Main navigation">
          {navItems.map(({ key, label, icon: Icon }) => (
            <button key={key} className={`nav-item ${view === key ? "active" : ""}`} onClick={() => setView(key)}>
              <Icon size={17} /><span>{label}</span>
              {key === "tasks" && openTasks.length > 0 && <span className="nav-count">{openTasks.length}</span>}
            </button>
          ))}
        </nav>
        <div className="sidebar-spacer" />
        <div className="privacy-note"><span className="privacy-dot" />{store.kind === "local" ? "On this computer only" : "Private to your account"}</div>
        {session && <button className="user-menu" onClick={() => void supabase?.auth.signOut()}>
          <span className="avatar">{session.user.email?.slice(0, 1).toUpperCase()}</span>
          <span className="user-copy"><strong>My workspace</strong><small>{session.user.email}</small></span>
          <LogOut size={15} />
        </button>}
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumb"><span>Workspace</span><span>/</span><strong>{title}</strong></div>
          <div className="topbar-actions"><button className="button secondary" title="Export CSV" onClick={exportCsv}><Download size={15} /> Export</button><label className="button secondary" title="Import CSV"><Upload size={15} /> Import<input type="file" accept=".csv,text/csv" hidden onChange={(event) => { const file = event.target.files?.[0]; event.target.value = ""; if (file) void importCsv(file); }} /></label><button className="button primary" onClick={() => view === "contacts" ? setShowContactForm(true) : setShowApplicationForm(true)}><Plus size={16} />{view === "contacts" ? "Add contact" : "Add application"}</button></div>
        </header>

        <div className="page-content">
          {notice && <div className="notice" role="status"><span>{notice}</span><button aria-label="Dismiss notice" onClick={() => setNotice("")}><X size={15} /></button></div>}
          {view === "today" && <TodayView applications={applications} goneQuiet={goneQuiet} overdueTasks={overdueTasks} todayTasks={todayTasks} allOpenTasks={openTasks} loading={loading} onComplete={completeTask} onOpenApplications={() => setView("applications")} onOpenTasks={() => setView("tasks")} onOpen={openOne} />}
          {view === "applications" && <ApplicationsView applications={filteredApplications} allCount={applications.length} layout={layout} setLayout={setLayout} search={search} setSearch={setSearch} workFilter={workFilter} setWorkFilter={setWorkFilter} visaFilter={visaFilter} setVisaFilter={setVisaFilter} loading={loading} onStageChange={changeStage} onOpen={openOne} />}
          {view === "contacts" && <ContactsView contacts={contacts} loading={loading} onBlock={(contact, on) => void run(() => store.saveContact(contact.id, { do_not_contact: on }))} onAdd={() => setShowContactForm(true)} />}
          {view === "tasks" && <TasksView tasks={openTasks} allTasks={tasks} loading={loading} onComplete={completeTask} />}
        </div>
      </main>

      {showApplicationForm && <Dialog title="Add an application" onClose={() => setShowApplicationForm(false)}><ApplicationForm onSubmit={addApplication} onCancel={() => setShowApplicationForm(false)} /></Dialog>}
      {role && store && <Dialog wide title={`${role.companyName}, ${role.job_title}`} onClose={() => setOpenRole(null)}>{notice && <p className="inline-help" role="status">{notice}</p>}<RolePage role={role} records={records} store={store} run={run} /></Dialog>}
      {closing && <Dialog title="Why did it close?" onClose={() => setClosing(null)}><div className="reasons">{rejectionReasons.map((reason: RejectionReason) => <button key={reason} className="button secondary" onClick={() => { setClosing(null); void run(() => store.saveRole(closing, { stage: "Rejected", rejection_reason: reason }), "Closed."); }}>{reason}</button>)}</div></Dialog>}
      {showContactForm && <Dialog title="Add a contact" onClose={() => setShowContactForm(false)}><ContactForm companies={records.companies.map((c) => c.name)} onSubmit={addContact} onCancel={() => setShowContactForm(false)} /></Dialog>}
    </div>
  );
}

function SetupScreen() {
  return <main className="auth-page"><section className="auth-card setup-card"><div className="brand-mark"><Briefcase size={19} /></div><p className="eyebrow">ONE-TIME SETUP</p><h1>Where should your records live?</h1><p className="muted"><strong>On this computer.</strong> Free, no account. In <code>skills/job-search-crm/scripts</code> run <code>python jobsearch.py start my-search</code>, then <code>python jobsearch.py serve my-search</code>.</p><p className="muted"><strong>In your own Supabase project,</strong> if you want it on your phone too. Run the files in <code>supabase/migrations</code> in order, create your user, put <code>VITE_SUPABASE_URL</code> and <code>VITE_SUPABASE_ANON_KEY</code> in <code>app/.env.local</code> and start the app again. Keep the service-role key out of the browser.</p></section></main>;
}

function TodayView({ applications, goneQuiet, overdueTasks, todayTasks, allOpenTasks, loading, onComplete, onOpenApplications, onOpenTasks, onOpen }: {
  applications: Application[]; goneQuiet: Application[]; overdueTasks: Task[]; todayTasks: Task[]; allOpenTasks: Task[]; loading: boolean;
  onComplete: (task: Task) => void; onOpenApplications: () => void; onOpenTasks: () => void; onOpen: (id: string) => void;
}) {
  const activeApplications = applications.filter((application) => !isTerminal(application.stage));
  const inInterview = applications.filter((application) => ["Recruiter Screen", "Hiring Manager", "GTME Take-Home", "Final Round"].includes(application.stage)).length;
  const best = applications.filter((a) => a.stage === "Target Company" && (a.fit_score ?? 0) >= 60).sort((a, b) => (b.fit_score ?? 0) - (a.fit_score ?? 0)).slice(0, 3);
  const offers = applications.filter((application) => application.stage === "Offer").length;
  return <>
    <div className="page-heading"><div><p className="eyebrow">YOUR JOB SEARCH, IN FOCUS</p><h1>Today</h1><p className="muted">The next right action for your GTM Engineering search.</p></div><button className="button secondary" onClick={onOpenTasks}><CalendarDays size={16} /> View task list <ArrowUpRight size={14} /></button></div>
    <section className="metric-grid">
      <Metric label="Active applications" value={activeApplications.length} detail="Across your pipeline" icon={<Briefcase size={17} />} />
      <Metric label="In interview" value={inInterview} detail="Recruiter to final round" icon={<Users size={17} />} />
      <Metric label="Offers" value={offers} detail="Keep the momentum" icon={<Sparkles size={17} />} />
      <Metric label="Overdue tasks" value={overdueTasks.length} detail="Ready for a follow-up" icon={<Clock3 size={17} />} accent={overdueTasks.length > 0} />
    </section>
    {best.length > 0 && <section className="panel best-panel"><div className="panel-heading"><div><p className="eyebrow">BEST FITS NOT APPLIED TO YET</p><h2>Work on these</h2></div></div>{best.map((a) => <div className="line" key={a.id}><span><strong>{a.companyName}, {a.job_title}</strong><br /><span className="muted">{a.fit_score}: {a.fit_reason}</span></span><button className="button secondary" onClick={() => onOpen(a.id)}>{a.draft_status === "Draft" ? "Read the draft" : a.draft_status === "Approved" ? "Send it yourself" : "Open"}</button></div>)}</section>}
    <div className="today-grid">
      <section className="panel task-panel">
        <div className="panel-heading"><div><p className="eyebrow">YOUR NEXT MOVES</p><h2>Follow-ups</h2></div><button className="link-button" onClick={onOpenTasks}>All tasks <ArrowUpRight size={14} /></button></div>
        {loading ? <p className="empty-state">Loading your tasks…</p> : allOpenTasks.length === 0 ? <EmptyState icon={<Check size={18} />} title="You're all caught up" copy="When an application moves to Applied or Referral Requested, a follow-up task will appear here." /> : <>
          {overdueTasks.length > 0 && <TaskGroup title="Overdue" tasks={overdueTasks} onComplete={onComplete} overdue />}
          {todayTasks.length > 0 && <TaskGroup title="Due today" tasks={todayTasks} onComplete={onComplete} />}
          {overdueTasks.length === 0 && todayTasks.length === 0 && <TaskGroup title="Coming up" tasks={allOpenTasks.slice(0, 5)} onComplete={onComplete} />}
        </>}
      </section>
      <section className="panel quiet-panel">
        <div className="panel-heading"><div><p className="eyebrow">KEEP THE MOMENTUM</p><h2>Gone quiet <span className="count-pill">{goneQuiet.length}</span></h2></div><button className="icon-button" title="No contact for more than 7 days"><Clock3 size={16} /></button></div>
        {goneQuiet.length === 0 ? <EmptyState icon={<Sparkles size={18} />} title="No quiet applications" copy="Your active applications have a recent contact or update." /> : <div className="quiet-list">{goneQuiet.slice(0, 5).map((application) => <div className="quiet-row" key={application.id}><div className="company-avatar">{application.companyName.slice(0, 1)}</div><div className="row-copy"><strong>{application.companyName}</strong><span>{application.job_title}</span></div><span className="days-quiet">{daysSince(lastTouch(application))}d</span><button className="icon-button" title="Open this role" onClick={() => onOpen(application.id)}><ArrowUpRight size={15} /></button></div>)}</div>}
      </section>
    </div>
    <section className="panel pipeline-panel"><div className="panel-heading"><div><p className="eyebrow">PIPELINE SNAPSHOT</p><h2>Your applications</h2></div><button className="link-button" onClick={onOpenApplications}>Open pipeline <ArrowUpRight size={14} /></button></div><div className="pipeline-counts">{pipelineStages.map((stage) => <div className="pipeline-count" key={stage}><span>{stage}</span><strong>{applications.filter((application) => application.stage === stage).length}</strong></div>)}</div></section>
  </>;
}

function Metric({ label, value, detail, icon, accent = false }: { label: string; value: number; detail: string; icon: ReactNode; accent?: boolean }) {
  return <article className={`metric-card ${accent ? "metric-alert" : ""}`}><div className="metric-top"><span>{label}</span><span className="metric-icon">{icon}</span></div><strong className="metric-value">{value}</strong><span className="metric-detail">{detail}</span></article>;
}

function ApplicationsView({ applications, allCount, layout, setLayout, search, setSearch, workFilter, setWorkFilter, visaFilter, setVisaFilter, loading, onStageChange, onOpen }: {
  applications: Application[]; allCount: number; layout: AppLayout; setLayout: (layout: AppLayout) => void; search: string; setSearch: (value: string) => void;
  workFilter: string; setWorkFilter: (value: string) => void; visaFilter: string; setVisaFilter: (value: string) => void; loading: boolean;
  onStageChange: (id: string, stage: PipelineStage) => void; onOpen: (id: string) => void;
}) {
  return <>
    <div className="page-heading"><div><p className="eyebrow">YOUR TARGET ACCOUNT PIPELINE</p><h1>Applications <span className="heading-count">{allCount}</span></h1><p className="muted">Move each opportunity forward, one thoughtful touch at a time.</p></div><div className="view-switch"><button className={layout === "board" ? "selected" : ""} onClick={() => setLayout("board")} title="Board view"><LayoutGrid size={16} /></button><button className={layout === "list" ? "selected" : ""} onClick={() => setLayout("list")} title="List view"><List size={16} /></button></div></div>
    <div className="filter-bar"><label className="search-box"><Search size={16} /><input placeholder="Search companies, roles, stack…" value={search} onChange={(event) => setSearch(event.target.value)} /></label><span className="filter-label"><Filter size={14} /> Filters</span><select value={workFilter} onChange={(event) => setWorkFilter(event.target.value)}><option>All work modes</option>{workModes.map((mode) => <option key={mode}>{mode}</option>)}</select><select value={visaFilter} onChange={(event) => setVisaFilter(event.target.value)}><option>Any visa</option>{visaStatuses.map((status) => <option key={status}>{status}</option>)}</select><span className="result-count">{applications.length} shown</span></div>
    {loading ? <div className="panel empty-state">Loading applications…</div> : layout === "board" ? <div className="kanban-board">{pipelineStages.map((stage) => <KanbanColumn key={stage} stage={stage} applications={applications.filter((application) => application.stage === stage)} onStageChange={onStageChange} onOpen={onOpen} />)}</div> : <ApplicationsTable applications={applications} onStageChange={onStageChange} onOpen={onOpen} />}
  </>;
}

function KanbanColumn({ stage, applications, onStageChange, onOpen }: { stage: PipelineStage; applications: Application[]; onStageChange: (id: string, stage: PipelineStage) => void; onOpen: (id: string) => void }) {
  return <section className="kanban-column" onDragOver={(event) => event.preventDefault()} onDrop={(event) => { event.preventDefault(); const id = event.dataTransfer.getData("text/plain"); if (id) onStageChange(id, stage); }}>
    <div className="column-heading"><span className={`stage-dot stage-${stageSlug(stage)}`} /><strong>{stage}</strong><span className="column-count">{applications.length}</span></div>
    <div className="column-cards">{applications.map((application) => <article className="application-card" key={application.id} draggable onDragStart={(event) => event.dataTransfer.setData("text/plain", application.id)}>
      <div className="card-company"><div className="company-avatar">{application.companyName.slice(0, 1)}</div><span>{application.companyName}</span><span className="drag-handle">⠿</span></div>
      <h3><button className="title-button" onClick={() => onOpen(application.id)}>{application.job_title}</button></h3>
      <div className="card-chips">{application.fit_score != null && <span className={`chip ${application.fit_score >= 60 ? "visa-chip" : ""}`} title={application.fit_reason ?? ""}>Fit {application.fit_score}</span>}<span className="chip"><MapPin size={12} />{application.work_mode ?? "Mode not stated"}</span>{application.visa_status !== "Not stated" && <span className="chip">Visa: {application.visa_status.toLowerCase()}</span>}{application.priority === "high" && <span className="chip">High priority</span>}</div>
      {application.gtm_tech_stack && <p className="stack-line">{application.gtm_tech_stack}</p>}
      {application.salary_range && <p className="salary-line">{application.salary_range}</p>}
      <select className="stage-select card-stage" aria-label={`Move ${application.job_title}`} value={application.stage} onChange={(event) => onStageChange(application.id, event.target.value as PipelineStage)}>{pipelineStages.map((s) => <option key={s}>{s}</option>)}</select>
      <div className="card-footer"><span><Clock3 size={13} /> {application.last_contacted_at ? `Contacted ${dateLabel(application.last_contacted_at)}` : "No contact logged"}</span>{application.job_url && <a href={application.job_url} target="_blank" rel="noreferrer" aria-label="Open job posting"><ExternalLink size={14} /></a>}</div>
    </article>)}{applications.length === 0 && <div className="column-empty">Drop an application here</div>}</div>
  </section>;
}

function ApplicationsTable({ applications, onStageChange, onOpen }: { applications: Application[]; onStageChange: (id: string, stage: PipelineStage) => void; onOpen: (id: string) => void }) {
  const [sortKey, setSortKey] = useState<"companyName" | "job_title" | "stage" | "work_mode" | "last_contacted_at" | "fit_score">("companyName");
  const [ascending, setAscending] = useState(true);
  const sortedApplications = [...applications].sort((a, b) => {
    const left = a[sortKey] ?? "";
    const right = b[sortKey] ?? "";
    return (sortKey === "fit_score" ? Number(left) - Number(right) : String(left).localeCompare(String(right))) * (ascending ? 1 : -1);
  });
  function sortButton(label: string, key: typeof sortKey) {
    return <button className="sort-button" onClick={() => { if (sortKey === key) setAscending(!ascending); else { setSortKey(key); setAscending(true); } }}>{label}{sortKey === key ? (ascending ? " ↑" : " ↓") : ""}</button>;
  }
  return <div className="panel table-wrap"><table><thead><tr><th>{sortButton("Company / role", "companyName")}</th><th>{sortButton("Fit", "fit_score")}</th><th>{sortButton("Stage", "stage")}</th><th>{sortButton("Work mode", "work_mode")}</th><th>Visa</th><th>Salary range</th><th>{sortButton("Last contacted", "last_contacted_at")}</th><th /></tr></thead><tbody>{sortedApplications.map((application) => <tr key={application.id}><td><button className="title-button" onClick={() => onOpen(application.id)}><strong>{application.companyName}</strong><span className="table-subtitle">{application.job_title}</span></button></td><td>{application.fit_score ?? "—"}</td><td><select className="stage-select" value={application.stage} onChange={(event) => onStageChange(application.id, event.target.value as PipelineStage)}>{pipelineStages.map((stage) => <option key={stage}>{stage}</option>)}</select></td><td>{application.work_mode ?? "Not stated"}</td><td>{application.visa_status}</td><td>{application.salary_range || "—"}</td><td>{application.last_contacted_at ? dateLabel(application.last_contacted_at) : "—"}</td><td>{application.job_url && <a className="icon-button" href={application.job_url} target="_blank" rel="noreferrer" title="Open job posting"><ExternalLink size={15} /></a>}</td></tr>)}</tbody></table>{applications.length === 0 && <EmptyState icon={<Briefcase size={18} />} title="No applications match" copy="Try changing your filters or add an application." />}</div>;
}

function ContactsView({ contacts, loading, onAdd, onBlock }: { contacts: Contact[]; loading: boolean; onAdd: () => void; onBlock: (contact: Contact, on: boolean) => void }) {
  return <>
    <div className="page-heading"><div><p className="eyebrow">PEOPLE WHO CAN HELP YOU MOVE FORWARD</p><h1>Recruiters & Hiring Managers <span className="heading-count">{contacts.length}</span></h1><p className="muted">Keep your relationships attached to the companies you’re targeting.</p></div><button className="button primary" onClick={onAdd}><Plus size={16} /> Add contact</button></div>
    <div className="panel table-wrap">{loading ? <p className="empty-state">Loading contacts…</p> : contacts.length === 0 ? <EmptyState icon={<Users size={18} />} title="Start with one warm connection" copy="Add a recruiter, hiring manager, or referral and connect them to a target company." /> : <table><thead><tr><th>Name</th><th>Company</th><th>Relationship</th><th>Email</th><th>LinkedIn</th><th>Don't contact</th></tr></thead><tbody>{contacts.map((contact) => <tr key={contact.id}><td><div className="contact-name"><div className="company-avatar">{contact.name.slice(0, 1)}</div><strong>{contact.name}</strong></div></td><td>{contact.companyName}</td><td><span className="role-pill">{contact.role}</span></td><td>{contact.email ? <a href={`mailto:${contact.email}`}>{contact.email}</a> : "—"}</td><td>{contact.linkedin_url ? <a href={contact.linkedin_url} target="_blank" rel="noreferrer">Open profile <ExternalLink size={12} /></a> : "—"}</td><td><input type="checkbox" aria-label={`Don't contact ${contact.name}`} checked={contact.do_not_contact} onChange={(event) => onBlock(contact, event.target.checked)} /></td></tr>)}</tbody></table>}</div>
  </>;
}

function TasksView({ tasks, allTasks, loading, onComplete }: { tasks: Task[]; allTasks: Task[]; loading: boolean; onComplete: (task: Task) => void }) {
  const [showCompleted, setShowCompleted] = useState(false);
  const completedTasks = allTasks.filter((task) => task.completed_at);
  const visible = showCompleted ? completedTasks : tasks;
  return <>
    <div className="page-heading"><div><p className="eyebrow">EVERY FOLLOW-UP, IN ONE PLACE</p><h1>Tasks <span className="heading-count">{tasks.length}</span></h1><p className="muted">The database creates a five-day follow-up when you apply or request a referral.</p></div><button className="button secondary" onClick={() => setShowCompleted(!showCompleted)}>{showCompleted ? "Show open tasks" : "Show completed"}<ChevronDown size={15} /></button></div>
    <div className="panel task-list-panel">{loading ? <p className="empty-state">Loading tasks…</p> : visible.length === 0 ? <EmptyState icon={<Check size={18} />} title={showCompleted ? "No completed tasks yet" : "No open tasks"} copy={showCompleted ? "Completed follow-ups will appear here." : "Move an application to Applied or Referral Requested to create your first follow-up."} /> : visible.map((task) => <div className={`task-row ${task.due_at < new Date().toISOString().slice(0, 10) && !task.completed_at ? "task-overdue" : ""}`} key={task.id}><button className={`task-check ${task.completed_at ? "checked" : ""}`} onClick={() => !task.completed_at && onComplete(task)} aria-label="Mark task complete">{task.completed_at ? <Check size={14} /> : null}</button><div className="task-main"><strong>{task.title}</strong><span>{task.automated ? "Automatic follow-up" : "Task"}</span></div><span className="task-due">{task.completed_at ? `Completed ${dateLabel(task.completed_at)}` : `Due ${dateLabel(task.due_at)}`}</span></div>)}</div>
  </>;
}

function TaskGroup({ title, tasks, onComplete, overdue = false }: { title: string; tasks: Task[]; onComplete: (task: Task) => void; overdue?: boolean }) {
  return <div className="task-group"><div className={`task-group-title ${overdue ? "overdue-label" : ""}`}>{title}<span>{tasks.length}</span></div>{tasks.map((task) => <div className="task-row" key={task.id}><button className="task-check" onClick={() => onComplete(task)} aria-label="Mark task complete" /><div className="task-main"><strong>{task.title}</strong><span>{task.automated ? "Automatic follow-up" : "Task"}</span></div><span className="task-due">{dateLabel(task.due_at)}</span></div>)}</div>;
}

function EmptyState({ icon, title, copy }: { icon: ReactNode; title: string; copy: string }) {
  return <div className="empty-state"><span className="empty-icon">{icon}</span><strong>{title}</strong><p>{copy}</p></div>;
}

function Dialog({ title, onClose, children, wide = false }: { title: string; onClose: () => void; children: ReactNode; wide?: boolean }) {
  useEffect(() => {
    const close = (event: KeyboardEvent) => { if (event.key === "Escape") onClose(); };
    addEventListener("keydown", close);
    return () => removeEventListener("keydown", close);
  }, [onClose]);
  return <div className="modal-backdrop" onMouseDown={(event) => { if (event.target === event.currentTarget && !wide) onClose(); }}><section className={`modal ${wide ? "modal-wide" : ""}`} role="dialog" aria-modal="true" aria-label={title}><header><h2>{title}</h2><button className="icon-button" onClick={onClose} aria-label="Close"><X size={17} /></button></header>{children}</section></div>;
}

function ApplicationForm({ onSubmit, onCancel }: { onSubmit: (event: FormEvent<HTMLFormElement>) => void; onCancel: () => void }) {
  return <form className="record-form" onSubmit={onSubmit}>
    <div className="form-grid"><label>Company<input name="company" required autoFocus /></label><label>Company website<input name="website" placeholder="acme.com" /></label></div>
    <label>Job title<input name="job_title" required /></label>
    <label>Link to the ad<input name="job_url" type="url" placeholder="https://" /></label>
    <div className="form-grid">
      <label>Stage<select name="stage" defaultValue="Target Company">{pipelineStages.filter((stage) => stage !== "Rejected").map((stage) => <option key={stage}>{stage}</option>)}</select></label>
      <label>Work mode<select name="work_mode" defaultValue=""><option value="">Not stated</option>{workModes.map((mode) => <option key={mode}>{mode}</option>)}</select></label>
      <label>Visa<select name="visa_status" defaultValue="Not stated">{visaStatuses.map((status) => <option key={status}>{status}</option>)}</select></label>
      <label>Pay<input name="salary_range" /></label>
    </div>
    <label>Tools they name<input name="gtm_tech_stack" /></label>
    <label className="check-label"><input name="form_only" type="checkbox" /> The ad says to use the form only</label>
    <div className="form-actions"><button type="button" className="button secondary" onClick={onCancel}>Cancel</button><button type="submit" className="button primary"><Plus size={15} /> Save application</button></div>
  </form>;
}

function ContactForm({ companies, onSubmit, onCancel }: { companies: string[]; onSubmit: (event: FormEvent<HTMLFormElement>) => void; onCancel: () => void }) {
  return <form className="record-form" onSubmit={onSubmit}>
    <label>Name<input name="name" required autoFocus /></label>
    <div className="form-grid"><label>Role<select name="role" defaultValue="Recruiter">{contactRoles.map((role: ContactRole) => <option key={role}>{role}</option>)}</select></label><label>Company (a new name adds it)<input name="company" list="companies" required /><datalist id="companies">{companies.map((name) => <option key={name} value={name} />)}</datalist></label></div>
    <label>Work email, if they published it<input name="email" type="email" /></label><label>Profile link<input name="linkedin_url" type="url" /></label><label>Where you found them<input name="source_note" /></label>
    <div className="form-actions"><button type="button" className="button secondary" onClick={onCancel}>Cancel</button><button type="submit" className="button primary"><Plus size={15} /> Save contact</button></div>
  </form>;
}

function stageSlug(stage: PipelineStage) {
  return stage.toLowerCase().replaceAll(" ", "-");
}

export default App;

