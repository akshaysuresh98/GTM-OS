import { useEffect, useMemo, useState, type FormEvent, type ReactNode } from "react";
import {
  ArrowUpRight,
  Briefcase,
  CalendarDays,
  Check,
  CheckSquare,
  ChevronDown,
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
import { contactRoles, pipelineStages, workModes, type ContactRole, type PipelineStage } from "./config/crmSchema";
import { supabase } from "./lib/supabase";
import type { Application, Contact, Task } from "./types";
import type { Session } from "@supabase/supabase-js";

type View = "today" | "applications" | "contacts" | "tasks";
type AppLayout = "board" | "list";

const navItems: { key: View; label: string; icon: typeof LayoutDashboard }[] = [
  { key: "today", label: "Today", icon: LayoutDashboard },
  { key: "applications", label: "Applications", icon: Briefcase },
  { key: "contacts", label: "Recruiters & Hiring Managers", icon: Users },
  { key: "tasks", label: "Tasks", icon: CheckSquare },
];

function dateLabel(value: string) {
  const date = value.length === 10 ? new Date(`${value}T12:00:00`) : new Date(value);
  return new Intl.DateTimeFormat(undefined, { month: "short", day: "numeric" }).format(date);
}

function daysSince(value: string | null) {
  if (!value) return 99;
  return Math.floor((Date.now() - new Date(value).getTime()) / 86_400_000);
}

function isTerminal(stage: PipelineStage) {
  return stage === "Offer" || stage === "Rejected";
}

function App() {
  const [session, setSession] = useState<Session | null>(null);
  const [view, setView] = useState<View>("today");
  const [layout, setLayout] = useState<AppLayout>("board");
  const [applications, setApplications] = useState<Application[]>([]);
  const [tasks, setTasks] = useState<Task[]>([]);
  const [contacts, setContacts] = useState<Contact[]>([]);
  const [loading, setLoading] = useState(false);
  const [notice, setNotice] = useState("");
  const [search, setSearch] = useState("");
  const [workFilter, setWorkFilter] = useState("All work modes");
  const [visaFilter, setVisaFilter] = useState("All sponsorship");
  const [showApplicationForm, setShowApplicationForm] = useState(false);
  const [showContactForm, setShowContactForm] = useState(false);
  const [authEmail, setAuthEmail] = useState("");
  const [authPassword, setAuthPassword] = useState("");
  const [authError, setAuthError] = useState("");
  const [signUp, setSignUp] = useState(false);

  useEffect(() => {
    if (!supabase) return;
    void supabase.auth.getSession().then(({ data }) => setSession(data.session));
    const { data } = supabase.auth.onAuthStateChange((_event, nextSession) => setSession(nextSession));
    return () => data.subscription.unsubscribe();
  }, []);

  async function refresh() {
    if (!supabase) return;
    setLoading(true);
    const [appsResult, tasksResult, contactsResult] = await Promise.all([
      supabase.from("applications").select("*, companies(name)").order("updated_at", { ascending: false }),
      supabase.from("tasks").select("id, application_id, title, due_at, completed_at, automated").order("due_at"),
      supabase.from("contacts").select("*, companies(name)").order("name"),
    ]);
    if (appsResult.error || tasksResult.error || contactsResult.error) {
      setNotice(appsResult.error?.message ?? tasksResult.error?.message ?? contactsResult.error?.message ?? "Could not load CRM records.");
    } else {
      setApplications((appsResult.data ?? []).map((row: any) => ({ ...row, companyName: row.companies?.name ?? "Company" })) as Application[]);
      setTasks((tasksResult.data ?? []) as Task[]);
      setContacts((contactsResult.data ?? []).map((row: any) => ({ ...row, companyName: row.companies?.name ?? "Company" })) as Contact[]);
    }
    setLoading(false);
  }

  useEffect(() => {
    if (session) void refresh();
  }, [session]);

  const openTasks = useMemo(() => tasks.filter((task) => !task.completed_at), [tasks]);
  const activeApplications = useMemo(() => applications.filter((application) => !isTerminal(application.stage)), [applications]);
  const goneQuiet = useMemo(
    () => activeApplications.filter((application) => daysSince(application.last_contacted_at ?? application.created_at) >= 7),
    [activeApplications],
  );
  const overdueTasks = openTasks.filter((task) => task.due_at < new Date().toISOString().slice(0, 10));
  const todayTasks = openTasks.filter((task) => task.due_at === new Date().toISOString().slice(0, 10));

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
    if (!supabase) return;
    const { error } = await supabase.from("applications").update({ stage }).eq("id", id);
    if (error) setNotice(error.message);
    else await refresh();
  }

  async function completeTask(task: Task) {
    if (!supabase) return;
    const { error } = await supabase.from("tasks").update({ completed_at: new Date().toISOString() }).eq("id", task.id);
    if (error) setNotice(error.message);
    else await refresh();
  }

  async function addApplication(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!supabase || !session) return;
    const form = new FormData(event.currentTarget);
    const companyName = String(form.get("company") ?? "").trim();
    const jobTitle = String(form.get("job_title") ?? "").trim();
    const existingCompany = await supabase.from("companies").select("id").ilike("name", companyName).maybeSingle();
    let companyId = existingCompany.data?.id as string | undefined;
    let companyError = existingCompany.error;
    if (!companyId && !companyError) {
      const createdCompany = await supabase.from("companies").insert({ user_id: session.user.id, name: companyName }).select("id").single();
      companyId = createdCompany.data?.id as string | undefined;
      companyError = createdCompany.error;
    }
    if (companyError || !companyId) {
      setNotice(companyError?.message ?? "Could not save company.");
      return;
    }
    const { error } = await supabase.from("applications").insert({
      user_id: session.user.id,
      company_id: companyId,
      job_title: jobTitle,
      job_url: String(form.get("job_url") ?? "") || null,
      salary_range: String(form.get("salary_range") ?? "") || null,
      work_mode: String(form.get("work_mode") ?? "Remote"),
      visa_sponsorship: form.get("visa_sponsorship") === "on",
      gtm_tech_stack: String(form.get("gtm_tech_stack") ?? "") || null,
      stage: String(form.get("stage") ?? "Target Company"),
    });
    if (error) setNotice(error.message);
    else {
      setShowApplicationForm(false);
      setNotice("Application added.");
      await refresh();
    }
  }

  async function addContact(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!supabase || !session) return;
    const form = new FormData(event.currentTarget);
    const companyId = String(form.get("company_id") ?? "");
    const { error } = await supabase.from("contacts").insert({
      user_id: session.user.id,
      company_id: companyId,
      name: String(form.get("name") ?? "").trim(),
      role: String(form.get("role") ?? "Recruiter"),
      email: String(form.get("email") ?? "") || null,
      linkedin_url: String(form.get("linkedin_url") ?? "") || null,
    });
    if (error) setNotice(error.message);
    else {
      setShowContactForm(false);
      setNotice("Contact added.");
      await refresh();
    }
  }

  if (!supabase) {
    return <SetupScreen />;
  }

  if (!session) {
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

  const companyOptions: [string, string][] = Array.from(new Map<string, string>(applications.map((application) => [application.company_id, application.companyName] as const)).entries());
  const title = navItems.find((item) => item.key === view)?.label ?? "Today";
  const filteredApplications = applications.filter((application) => {
    const query = search.trim().toLowerCase();
    const matchesSearch = !query || `${application.job_title} ${application.companyName} ${application.gtm_tech_stack ?? ""}`.toLowerCase().includes(query);
    const matchesWork = workFilter === "All work modes" || application.work_mode === workFilter;
    const matchesVisa = visaFilter === "All sponsorship" || (visaFilter === "Sponsorship available" ? application.visa_sponsorship : !application.visa_sponsorship);
    return matchesSearch && matchesWork && matchesVisa;
  });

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
        <div className="privacy-note"><span className="privacy-dot" />Private to your account</div>
        <button className="user-menu" onClick={() => void supabase?.auth.signOut()}>
          <span className="avatar">{session.user.email?.slice(0, 1).toUpperCase()}</span>
          <span className="user-copy"><strong>My workspace</strong><small>{session.user.email}</small></span>
          <LogOut size={15} />
        </button>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumb"><span>Workspace</span><span>/</span><strong>{title}</strong></div>
          <div className="topbar-actions"><div className="sync-indicator"><span /> Supabase synced</div><button className="button primary" onClick={() => view === "contacts" ? setShowContactForm(true) : setShowApplicationForm(true)}><Plus size={16} />{view === "contacts" ? "Add contact" : "Add application"}</button></div>
        </header>

        <div className="page-content">
          {notice && <div className="notice" role="status"><span>{notice}</span><button aria-label="Dismiss notice" onClick={() => setNotice("")}><X size={15} /></button></div>}
          {view === "today" && <TodayView applications={applications} goneQuiet={goneQuiet} overdueTasks={overdueTasks} todayTasks={todayTasks} allOpenTasks={openTasks} loading={loading} onComplete={completeTask} onOpenApplications={() => setView("applications")} onOpenTasks={() => setView("tasks")} />}
          {view === "applications" && <ApplicationsView applications={filteredApplications} allCount={applications.length} layout={layout} setLayout={setLayout} search={search} setSearch={setSearch} workFilter={workFilter} setWorkFilter={setWorkFilter} visaFilter={visaFilter} setVisaFilter={setVisaFilter} loading={loading} onStageChange={changeStage} />}
          {view === "contacts" && <ContactsView contacts={contacts} loading={loading} onAdd={() => setShowContactForm(true)} />}
          {view === "tasks" && <TasksView tasks={openTasks} allTasks={tasks} loading={loading} onComplete={completeTask} />}
        </div>
      </main>

      {showApplicationForm && <Dialog title="Add an application" onClose={() => setShowApplicationForm(false)}><ApplicationForm onSubmit={addApplication} onCancel={() => setShowApplicationForm(false)} /></Dialog>}
      {showContactForm && <Dialog title="Add a contact" onClose={() => setShowContactForm(false)}><ContactForm companies={companyOptions} onSubmit={addContact} onCancel={() => setShowContactForm(false)} /></Dialog>}
    </div>
  );
}

function SetupScreen() {
  return <main className="auth-page"><section className="auth-card setup-card"><div className="brand-mark"><Briefcase size={19} /></div><p className="eyebrow">ONE-TIME SETUP</p><h1>Connect your CRM</h1><p className="muted">Add your Supabase project URL and anon key to <code>app/.env.local</code>, then reload this page. Keep the service-role key out of the browser.</p><ol><li>Run the SQL migration from <code>supabase/migrations</code>.</li><li>Create your user in Supabase Authentication.</li><li>Set <code>VITE_SUPABASE_URL</code> and <code>VITE_SUPABASE_ANON_KEY</code>.</li></ol></section></main>;
}

function TodayView({ applications, goneQuiet, overdueTasks, todayTasks, allOpenTasks, loading, onComplete, onOpenApplications, onOpenTasks }: {
  applications: Application[]; goneQuiet: Application[]; overdueTasks: Task[]; todayTasks: Task[]; allOpenTasks: Task[]; loading: boolean;
  onComplete: (task: Task) => void; onOpenApplications: () => void; onOpenTasks: () => void;
}) {
  const activeApplications = applications.filter((application) => !isTerminal(application.stage));
  const inInterview = applications.filter((application) => ["Recruiter Screen", "Hiring Manager", "GTME Take-Home", "Final Round"].includes(application.stage)).length;
  const offers = applications.filter((application) => application.stage === "Offer").length;
  return <>
    <div className="page-heading"><div><p className="eyebrow">YOUR JOB SEARCH, IN FOCUS</p><h1>Today</h1><p className="muted">The next right action for your GTM Engineering search.</p></div><button className="button secondary" onClick={onOpenTasks}><CalendarDays size={16} /> View task list <ArrowUpRight size={14} /></button></div>
    <section className="metric-grid">
      <Metric label="Active applications" value={activeApplications.length} detail="Across your pipeline" icon={<Briefcase size={17} />} />
      <Metric label="In interview" value={inInterview} detail="Recruiter to final round" icon={<Users size={17} />} />
      <Metric label="Offers" value={offers} detail="Keep the momentum" icon={<Sparkles size={17} />} />
      <Metric label="Overdue tasks" value={overdueTasks.length} detail="Ready for a follow-up" icon={<Clock3 size={17} />} accent={overdueTasks.length > 0} />
    </section>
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
        <div className="panel-heading"><div><p className="eyebrow">KEEP THE MOMENTUM</p><h2>Gone quiet <span className="count-pill">{goneQuiet.length}</span></h2></div><button className="icon-button" title="Applications with no contact in 7+ days"><Clock3 size={16} /></button></div>
        {goneQuiet.length === 0 ? <EmptyState icon={<Sparkles size={18} />} title="No quiet applications" copy="Your active applications have a recent contact or update." /> : <div className="quiet-list">{goneQuiet.slice(0, 5).map((application) => <div className="quiet-row" key={application.id}><div className="company-avatar">{application.companyName.slice(0, 1)}</div><div className="row-copy"><strong>{application.companyName}</strong><span>{application.job_title}</span></div><span className="days-quiet">{daysSince(application.last_contacted_at ?? application.created_at)}d</span><button className="icon-button" title="Open applications" onClick={onOpenApplications}><ArrowUpRight size={15} /></button></div>)}</div>}
      </section>
    </div>
    <section className="panel pipeline-panel"><div className="panel-heading"><div><p className="eyebrow">PIPELINE SNAPSHOT</p><h2>Your applications</h2></div><button className="link-button" onClick={onOpenApplications}>Open pipeline <ArrowUpRight size={14} /></button></div><div className="pipeline-counts">{pipelineStages.map((stage) => <div className="pipeline-count" key={stage}><span>{stage}</span><strong>{applications.filter((application) => application.stage === stage).length}</strong></div>)}</div></section>
  </>;
}

function Metric({ label, value, detail, icon, accent = false }: { label: string; value: number; detail: string; icon: ReactNode; accent?: boolean }) {
  return <article className={`metric-card ${accent ? "metric-alert" : ""}`}><div className="metric-top"><span>{label}</span><span className="metric-icon">{icon}</span></div><strong className="metric-value">{value}</strong><span className="metric-detail">{detail}</span></article>;
}

function ApplicationsView({ applications, allCount, layout, setLayout, search, setSearch, workFilter, setWorkFilter, visaFilter, setVisaFilter, loading, onStageChange }: {
  applications: Application[]; allCount: number; layout: AppLayout; setLayout: (layout: AppLayout) => void; search: string; setSearch: (value: string) => void;
  workFilter: string; setWorkFilter: (value: string) => void; visaFilter: string; setVisaFilter: (value: string) => void; loading: boolean;
  onStageChange: (id: string, stage: PipelineStage) => void;
}) {
  return <>
    <div className="page-heading"><div><p className="eyebrow">YOUR TARGET ACCOUNT PIPELINE</p><h1>Applications <span className="heading-count">{allCount}</span></h1><p className="muted">Move each opportunity forward, one thoughtful touch at a time.</p></div><div className="view-switch"><button className={layout === "board" ? "selected" : ""} onClick={() => setLayout("board")} title="Board view"><LayoutGrid size={16} /></button><button className={layout === "list" ? "selected" : ""} onClick={() => setLayout("list")} title="List view"><List size={16} /></button></div></div>
    <div className="filter-bar"><label className="search-box"><Search size={16} /><input placeholder="Search companies, roles, stack…" value={search} onChange={(event) => setSearch(event.target.value)} /></label><span className="filter-label"><Filter size={14} /> Filters</span><select value={workFilter} onChange={(event) => setWorkFilter(event.target.value)}><option>All work modes</option>{workModes.map((mode) => <option key={mode}>{mode}</option>)}</select><select value={visaFilter} onChange={(event) => setVisaFilter(event.target.value)}><option>All sponsorship</option><option>Sponsorship available</option><option>No sponsorship</option></select><span className="result-count">{applications.length} shown</span></div>
    {loading ? <div className="panel empty-state">Loading applications…</div> : layout === "board" ? <div className="kanban-board">{pipelineStages.map((stage) => <KanbanColumn key={stage} stage={stage} applications={applications.filter((application) => application.stage === stage)} onStageChange={onStageChange} />)}</div> : <ApplicationsTable applications={applications} onStageChange={onStageChange} />}
  </>;
}

function KanbanColumn({ stage, applications, onStageChange }: { stage: PipelineStage; applications: Application[]; onStageChange: (id: string, stage: PipelineStage) => void }) {
  return <section className="kanban-column" onDragOver={(event) => event.preventDefault()} onDrop={(event) => { event.preventDefault(); const id = event.dataTransfer.getData("text/plain"); if (id) onStageChange(id, stage); }}>
    <div className="column-heading"><span className={`stage-dot stage-${stageSlug(stage)}`} /><strong>{stage}</strong><span className="column-count">{applications.length}</span></div>
    <div className="column-cards">{applications.map((application) => <article className="application-card" key={application.id} draggable onDragStart={(event) => event.dataTransfer.setData("text/plain", application.id)}>
      <div className="card-company"><div className="company-avatar">{application.companyName.slice(0, 1)}</div><span>{application.companyName}</span><span className="drag-handle">⠿</span></div>
      <h3>{application.job_title}</h3>
      <div className="card-chips"><span className="chip"><MapPin size={12} />{application.work_mode}</span>{application.visa_sponsorship && <span className="chip visa-chip">Visa sponsor</span>}</div>
      {application.gtm_tech_stack && <p className="stack-line">{application.gtm_tech_stack}</p>}
      {application.salary_range && <p className="salary-line">{application.salary_range}</p>}
      <div className="card-footer"><span><Clock3 size={13} /> {application.last_contacted_at ? `Contacted ${dateLabel(application.last_contacted_at)}` : "No contact logged"}</span>{application.job_url && <a href={application.job_url} target="_blank" rel="noreferrer" aria-label="Open job posting"><ExternalLink size={14} /></a>}</div>
    </article>)}{applications.length === 0 && <div className="column-empty">Drop an application here</div>}</div>
  </section>;
}

function ApplicationsTable({ applications, onStageChange }: { applications: Application[]; onStageChange: (id: string, stage: PipelineStage) => void }) {
  const [sortKey, setSortKey] = useState<"companyName" | "job_title" | "stage" | "work_mode" | "last_contacted_at">("companyName");
  const [ascending, setAscending] = useState(true);
  const sortedApplications = [...applications].sort((a, b) => {
    const left = a[sortKey] ?? "";
    const right = b[sortKey] ?? "";
    return String(left).localeCompare(String(right)) * (ascending ? 1 : -1);
  });
  function sortButton(label: string, key: typeof sortKey) {
    return <button className="sort-button" onClick={() => { if (sortKey === key) setAscending(!ascending); else { setSortKey(key); setAscending(true); } }}>{label}{sortKey === key ? (ascending ? " ↑" : " ↓") : ""}</button>;
  }
  return <div className="panel table-wrap"><table><thead><tr><th>{sortButton("Company / role", "companyName")}</th><th>{sortButton("Stage", "stage")}</th><th>{sortButton("Work mode", "work_mode")}</th><th>Visa</th><th>Salary range</th><th>{sortButton("Last contacted", "last_contacted_at")}</th><th /></tr></thead><tbody>{sortedApplications.map((application) => <tr key={application.id}><td><strong>{application.companyName}</strong><span className="table-subtitle">{application.job_title}</span></td><td><select className="stage-select" value={application.stage} onChange={(event) => onStageChange(application.id, event.target.value as PipelineStage)}>{pipelineStages.map((stage) => <option key={stage}>{stage}</option>)}</select></td><td>{application.work_mode}</td><td>{application.visa_sponsorship ? <span className="visa-yes">Available</span> : <span className="muted">Not listed</span>}</td><td>{application.salary_range || "—"}</td><td>{application.last_contacted_at ? dateLabel(application.last_contacted_at) : "—"}</td><td>{application.job_url && <a className="icon-button" href={application.job_url} target="_blank" rel="noreferrer" title="Open job posting"><ExternalLink size={15} /></a>}</td></tr>)}</tbody></table>{applications.length === 0 && <EmptyState icon={<Briefcase size={18} />} title="No applications match" copy="Try changing your filters or add an application." />}</div>;
}

function ContactsView({ contacts, loading, onAdd }: { contacts: Contact[]; loading: boolean; onAdd: () => void }) {
  return <>
    <div className="page-heading"><div><p className="eyebrow">PEOPLE WHO CAN HELP YOU MOVE FORWARD</p><h1>Recruiters & Hiring Managers <span className="heading-count">{contacts.length}</span></h1><p className="muted">Keep your relationships attached to the companies you’re targeting.</p></div><button className="button primary" onClick={onAdd}><Plus size={16} /> Add contact</button></div>
    <div className="panel table-wrap">{loading ? <p className="empty-state">Loading contacts…</p> : contacts.length === 0 ? <EmptyState icon={<Users size={18} />} title="Start with one warm connection" copy="Add a recruiter, hiring manager, or referral and connect them to a target company." /> : <table><thead><tr><th>Name</th><th>Company</th><th>Relationship</th><th>Email</th><th>LinkedIn</th></tr></thead><tbody>{contacts.map((contact) => <tr key={contact.id}><td><div className="contact-name"><div className="company-avatar">{contact.name.slice(0, 1)}</div><strong>{contact.name}</strong></div></td><td>{contact.companyName}</td><td><span className="role-pill">{contact.role}</span></td><td>{contact.email ? <a href={`mailto:${contact.email}`}>{contact.email}</a> : "—"}</td><td>{contact.linkedin_url ? <a href={contact.linkedin_url} target="_blank" rel="noreferrer">Open profile <ExternalLink size={12} /></a> : "—"}</td></tr>)}</tbody></table>}</div>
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

function Dialog({ title, onClose, children }: { title: string; onClose: () => void; children: ReactNode }) {
  return <div className="modal-backdrop" onMouseDown={(event) => { if (event.target === event.currentTarget) onClose(); }}><section className="modal" role="dialog" aria-modal="true" aria-label={title}><header><h2>{title}</h2><button className="icon-button" onClick={onClose} aria-label="Close"><X size={17} /></button></header>{children}</section></div>;
}

function ApplicationForm({ onSubmit, onCancel }: { onSubmit: (event: FormEvent<HTMLFormElement>) => void; onCancel: () => void }) {
  return <form className="record-form" onSubmit={onSubmit}>
    <label>Company<input name="company" placeholder="Company name" required autoFocus /></label>
    <label>Job title<input name="job_title" placeholder="GTM Engineer" required /></label>
    <div className="form-grid"><label>Stage<select name="stage" defaultValue="Target Company">{pipelineStages.map((stage) => <option key={stage}>{stage}</option>)}</select></label><label>Work mode<select name="work_mode" defaultValue="Remote">{workModes.map((mode) => <option key={mode}>{mode}</option>)}</select></label></div>
    <label>Job posting URL<input name="job_url" type="url" placeholder="https://…" /></label>
    <div className="form-grid"><label>Salary range<input name="salary_range" placeholder="$140k–$180k" /></label><label>GTM tech stack<input name="gtm_tech_stack" placeholder="HubSpot, Clay, dbt…" /></label></div>
    <label className="check-label"><input name="visa_sponsorship" type="checkbox" /> Visa sponsorship available</label>
    <div className="form-actions"><button type="button" className="button secondary" onClick={onCancel}>Cancel</button><button type="submit" className="button primary"><Plus size={15} /> Save application</button></div>
  </form>;
}

function ContactForm({ companies, onSubmit, onCancel }: { companies: [string, string][]; onSubmit: (event: FormEvent<HTMLFormElement>) => void; onCancel: () => void }) {
  return <form className="record-form" onSubmit={onSubmit}>
    {companies.length === 0 ? <p className="inline-help">Add an application first so this contact can be linked to a company.</p> : <>
      <label>Name<input name="name" placeholder="Contact name" required autoFocus /></label>
      <div className="form-grid"><label>Role<select name="role" defaultValue="Recruiter">{contactRoles.map((role: ContactRole) => <option key={role}>{role}</option>)}</select></label><label>Company<select name="company_id" required>{companies.map(([id, name]) => <option key={id} value={id}>{name}</option>)}</select></label></div>
      <label>Email<input name="email" type="email" placeholder="name@company.com" /></label><label>LinkedIn URL<input name="linkedin_url" type="url" placeholder="https://linkedin.com/in/…" /></label>
      <div className="form-actions"><button type="button" className="button secondary" onClick={onCancel}>Cancel</button><button type="submit" className="button primary"><Plus size={15} /> Save contact</button></div>
    </>}
  </form>;
}

function stageSlug(stage: PipelineStage) {
  return stage.toLowerCase().replaceAll(" ", "-");
}

export default App;

