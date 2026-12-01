import { useCallback, useEffect, useState, type FormEvent } from 'react'
import { Activity, ArrowLeft, ArrowRight, Bot, Check, CircleHelp, Clock3, Code2, FileText, Plus, RefreshCw, Send, ShieldCheck, Sparkles, X } from 'lucide-react'
import { request } from '../api'
import type { Workflow } from '../types'
import WorkflowCard from '../components/WorkflowCard'
import ReviewPanel from '../review/ReviewPanel'
import StateBadge from '../workflow/StateBadge'

const steps = ['STORY_RECEIVED', 'PLANNING', 'PLAN_READY', 'IMPLEMENTATION', 'TESTING', 'REVIEW_PENDING', 'APPROVED']

export default function App() {
  const [items, setItems] = useState<Workflow[]>([])
  const [selected, setSelected] = useState<Workflow | null>(null)
  const [creating, setCreating] = useState(false)
  const [project, setProject] = useState('')
  const [story, setStory] = useState('')
  const [constraints, setConstraints] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [files, setFiles] = useState<{path:string;bytes:number}[]>([])
  const [fileContent, setFileContent] = useState<{path:string;content:string}|null>(null)
  const refresh = useCallback(async () => {
    try { const data = await request<Workflow[]>('/workflows'); setItems(data); if (selected) setSelected(data.find(w => w.id === selected.id) || selected) }
    catch (e) { setError(e instanceof Error ? e.message : 'Could not connect to the workflow API.') }
  }, [selected])
  useEffect(() => { void refresh(); const timer = window.setInterval(() => void refresh(), 6000); return () => window.clearInterval(timer) }, [refresh])
  const act = async (path: string, body?: unknown) => {
    if (!selected) return
    setBusy(true); setError('')
    try { const updated = await request<Workflow>(`/workflows/${selected.id}${path}`, { method: 'POST', body: body === undefined ? undefined : JSON.stringify(body) }); setSelected(updated); await refresh() }
    catch (e) { setError(e instanceof Error ? e.message : 'The request failed.') }
    finally { setBusy(false) }
  }
  useEffect(() => {
    if (!selected) { setFiles([]); setFileContent(null); return }
    void request<{files:{path:string;bytes:number}[]}>(`/workflows/${selected.id}/files`).then(result => {
      setFiles(result.files)
      if (result.files[0]) void request<{path:string;content:string}>(`/workflows/${selected.id}/files/${encodeURIComponent(result.files[0].path)}`).then(setFileContent).catch(() => setFileContent(null))
      else setFileContent(null)
    }).catch(() => setFiles([]))
  }, [selected?.id, selected?.updated_at])
  const openFile = async (path: string) => {
    if (!selected) return
    try { setFileContent(await request<{path:string;content:string}>(`/workflows/${selected.id}/files/${encodeURIComponent(path)}`)) }
    catch (e) { setError(e instanceof Error ? e.message : 'Could not read generated file.') }
  }
  const create = async (e: FormEvent) => {
    e.preventDefault(); setBusy(true); setError('')
    try { const created = await request<Workflow>('/workflows', { method: 'POST', body: JSON.stringify({ project_name: project, story, constraints, stack: { backend: 'Python + FastAPI', orchestration: 'LangGraph', frontend: 'React + TypeScript', database: 'PostgreSQL' } }) }); setCreating(false); setProject(''); setStory(''); setConstraints(''); setSelected(created); await refresh() }
    catch (err) { setError(err instanceof Error ? err.message : 'Could not create workflow.') }
    finally { setBusy(false) }
  }
  const isPlanReview = selected?.state === 'PLAN_READY'
  const canReview = selected?.state === 'REVIEW_PENDING' || selected?.state === 'REVISION_REQUIRED'
  const wasRejected = selected?.state === 'FAILED' && selected.events.some(event => event.actor === 'human' && event.details?.decision === 'reject')
  const currentStep = selected ? Math.max(0, steps.indexOf(selected.state)) : 0

  return <div className="app-shell">
    <aside className="sidebar">
      <div className="brand"><div className="brand-mark"><Sparkles size={18} /></div><div><strong>atelier</strong><small>AGENT WORKFLOW</small></div></div>
      <div className="workspace-label">WORKSPACE</div>
      <button className="nav-item active"><Activity size={16} />Workflows<span className="nav-count">{items.length}</span></button>
      <div className="sidebar-bottom"><div className="connection"><span className="online-dot" />Local workspace</div><div className="profile"><div className="avatar">H</div><div><strong>Human reviewer</strong><small>Decision authority</small></div><CircleHelp size={16} className="muted" /></div></div>
    </aside>
    <main className="main-area">
      <header className="topbar"><div className="breadcrumbs"><span>Workspace</span><span className="crumb-slash">/</span><b>{selected ? selected.project_name : 'Workflows'}</b></div><div className="top-right"><span className="top-live"><i />Agents ready</span><button className="icon-button" title="Refresh" onClick={() => void refresh()}><RefreshCw size={16} /></button></div></header>
      {error && <div className="toast-error"><X size={16} />{error}<button onClick={() => setError('')}><X size={14} /></button></div>}
      {!selected ? <section className="dashboard">
        <div className="welcome-row"><div><div className="eyebrow">{new Date().toLocaleDateString(undefined, { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric' }).toUpperCase()} <span className="eyebrow-dot">�</span> WORKSPACE OVERVIEW</div><h1>Good work starts<br />with a clear plan<span className="accent">.</span></h1><p className="welcome-copy">Turn a user story into a reviewed application with planning, implementation, and human approval at every critical step.</p></div><div className="welcome-illustration"><div className="orbit orbit-one"/><div className="orbit orbit-two"/><div className="orbit-center"><Bot size={28}/></div><span className="orbit-node node-a"><FileText size={14}/></span><span className="orbit-node node-b"><Code2 size={14}/></span><span className="orbit-node node-c"><ShieldCheck size={14}/></span></div></div>
        <div className="stats-row"><div className="stat"><span>ACTIVE WORKFLOWS</span><strong>{items.filter(i => !['APPROVED','MERGED','FAILED','CANCELLED'].includes(i.state)).length.toString().padStart(2,'0')}</strong><small><Activity size={13}/> Across all stages</small></div><div className="stat"><span>AWAITING REVIEW</span><strong>{items.filter(i => ['PLAN_READY','REVIEW_PENDING','REVISION_REQUIRED'].includes(i.state)).length.toString().padStart(2,'0')}</strong><small><Clock3 size={13}/> Needs your input</small></div><div className="stat"><span>APPROVED</span><strong>{items.filter(i => ['APPROVED','MERGED'].includes(i.state)).length.toString().padStart(2,'0')}</strong><small><Check size={13}/> Human accepted</small></div></div>
        <div className="section-heading"><div><div className="eyebrow">YOUR PROJECTS</div><h2>Recent workflows</h2></div><button className="button button-dark" onClick={() => setCreating(true)}><Plus size={16}/>New workflow</button></div>
        {items.length ? <div className="workflow-grid">{items.map(w => <WorkflowCard key={w.id} workflow={w} onOpen={() => { setSelected(w); setError('') }} />)}</div> : <div className="empty-state"><div className="empty-symbol"><Sparkles size={20}/></div><h3>Your next project starts here</h3><p>Share a user story and the Planner Agent will turn it into an actionable development plan.</p><button className="button button-dark" onClick={() => setCreating(true)}><Plus size={16}/>Create your first workflow</button></div>}
      </section> : <section className="detail-page">
        <button className="back-link" onClick={() => { setSelected(null); setError('') }}><ArrowLeft size={15}/>All workflows</button>
        <div className="detail-title-row"><div><div className="eyebrow">WORKFLOW DETAIL <span className="eyebrow-dot">�</span> {selected.id.slice(0,8).toUpperCase()}</div><h1>{selected.project_name}</h1><p>{selected.story}</p></div><StateBadge state={selected.state}/></div>
        <div className="pipeline">{steps.map((step, index) => <div className={`pipeline-step ${index < currentStep ? 'done' : index === currentStep ? 'current' : ''}`} key={step}><span>{index < currentStep ? <Check size={13}/> : index + 1}</span><small>{step.replaceAll('_',' ').replace('PLAN READY','Plan review').replace('IMPLEMENTATION','Build').replace('REVIEW PENDING','Code review')}</small>{index < steps.length - 1 && <i/>}</div>)}</div>
        {selected.state === 'STORY_RECEIVED' && <div className="next-action"><div className="action-icon"><Sparkles size={18}/></div><div><strong>Ready to plan</strong><p>The Planner Agent will identify requirements, architecture, tasks, and acceptance criteria.</p></div><button className="button button-dark" disabled={busy} onClick={() => void act('/plan')}><Sparkles size={15}/>Generate plan<ArrowRight size={15}/></button></div>}
        {selected.state === 'IMPLEMENTATION' && <div className="next-action"><div className="action-icon"><Code2 size={18}/></div><div><strong>Plan approved � ready to build</strong><p>The Coding Agent will create the planned files in an isolated project workspace.</p></div><button className="button button-dark" disabled={busy} onClick={() => void act('/implement')}><Code2 size={15}/>Implement plan<ArrowRight size={15}/></button></div>}
        {selected.state === 'FAILED' && !wasRejected && <div className="next-action"><div className="action-icon"><RefreshCw size={18}/></div><div><strong>Retry this workflow</strong><p>{selected.plan ? 'Retry implementation using the saved approved plan.' : 'Check LLM configuration, then try generating the plan again.'}</p></div><button className="button button-dark" disabled={busy} onClick={() => void act(selected.plan ? '/implement' : '/plan')}><RefreshCw size={15}/>{selected.plan ? 'Retry implementation' : 'Retry planning'}</button></div>}
        {wasRejected && <div className="notice"><X size={16}/><span>The human reviewer rejected this implementation. This workflow is closed.</span></div>}
        {selected.plan && <div className="content-grid"><div className="detail-main">
          <section className="panel"><div className="panel-head"><div><span className="eyebrow">PLANNER AGENT</span><h2>Development plan</h2></div><span className="panel-mark"><Sparkles size={15}/></span></div><p className="plan-summary">{selected.plan.summary}</p>
            <div className="subsection"><h3>Requirements</h3><div className="requirements-grid">{Object.entries(selected.plan.requirements || {}).map(([key, values]) => <div key={key}><span className="requirement-label">{key.replaceAll('_',' ')}</span><ul>{values.map(v => <li key={v}>{v}</li>)}</ul></div>)}</div></div>
            <div className="subsection"><h3>Architecture</h3><pre className="json-card">{JSON.stringify(selected.plan.architecture, null, 2)}</pre></div>
            <div className="subsection"><h3>Implementation tasks <span className="count-pill">{selected.plan.tasks?.length || 0}</span></h3><div className="task-list">{selected.plan.tasks?.map(t => <article className="task-row" key={t.id}><span className="task-id">{t.id}</span><div><strong>{t.name}</strong><p>{t.description}</p>{t.acceptance_criteria?.map(c => <small key={c}><Check size={12}/>{c}</small>)}</div></article>)}</div></div>
            <div className="subsection"><h3>Acceptance criteria</h3><ul className="clean-list">{selected.plan.acceptance_criteria?.map(c => <li key={c}><Check size={14}/>{c}</li>)}</ul></div>
          </section>
          {files.length > 0 && <section className="panel code-panel"><div className="panel-head"><div><span className="eyebrow">CODING AGENT OUTPUT</span><h2>Generated files <span className="count-pill">{files.length}</span></h2></div><span className="panel-mark"><Code2 size={15}/></span></div><div className="file-browser"><nav>{files.map(file => <button key={file.path} className={fileContent?.path===file.path?'file-active':''} onClick={() => void openFile(file.path)}><FileText size={13}/><span>{file.path}</span></button>)}</nav><pre><code>{fileContent?.content || 'Choose a file to preview.'}</code></pre></div></section>}
          {selected.events.filter(event => typeof event.details?.status === 'string').map((event, index) => <section className="panel test-report" key={`test-${index}`}><span className="eyebrow">ISOLATED TEST RUN</span><h3>{event.details.passed === true ? 'Tests passed' : event.details.status === 'not_configured' ? 'Tests were not run' : 'Tests need attention'}</h3><p>{typeof event.details.message === 'string' ? event.details.message : `Sandbox result: ${event.details.status}`}</p>{typeof event.details.stdout === 'string' && <details><summary>Execution output</summary><pre>{`${event.details.stdout}${event.details.stderr || ''}`.slice(-4000)}</pre></details>}</section>)}
          {(isPlanReview || canReview) && <ReviewPanel busy={busy} allowPlanRevision={!isPlanReview} onSubmit={(decision, feedback) => void act(isPlanReview ? '/plan-decision' : '/review', { decision, feedback })}/>}
          {selected.state === 'PLAN_REVISION_REQUIRED' && <div className="next-action"><div className="action-icon"><RefreshCw size={18}/></div><div><strong>Plan revision requested</strong><p>{selected.feedback}</p></div><button className="button button-dark" disabled={busy} onClick={() => void act('/plan')}><RefreshCw size={15}/>Revise plan</button></div>}
          {selected.state === 'REVISION_REQUIRED' && <div className="notice"><RefreshCw size={15}/><span>Feedback saved. The Coding Agent can now implement the requested changes.</span><button className="button button-light" disabled={busy} onClick={() => void act('/implement')}>Continue revision<ArrowRight size={14}/></button></div>}
          {selected.state === 'REVIEW_PENDING' && <div className="notice"><ShieldCheck size={16}/><span>Implementation is ready for your review. Generated code has not been merged.</span></div>}
        </div><aside className="detail-side"><div className="panel side-panel"><span className="eyebrow">WORKFLOW ACTIVITY</span><h3>Timeline</h3><div className="timeline">{[...selected.events].reverse().map((event, i) => <div className="timeline-item" key={`${event.to_state}-${i}`}><span className={`timeline-dot ${i===0?'latest':''}`}/><div><strong>{event.to_state.replaceAll('_',' ')}</strong><small>{event.actor} � {new Date(event.created_at).toLocaleString()}</small>{typeof event.details?.summary === 'string' && <p>{event.details.summary}</p>}{typeof event.details?.message === 'string' && <p>{event.details.message}</p>}</div></div>)}</div></div>
          <div className="panel side-panel"><span className="eyebrow">WORKFLOW CONTEXT</span><h3>Project details</h3><div className="context-line"><span>Current iteration</span><b>{selected.iteration + 1}</b></div><div className="context-line"><span>Stack</span><b>{Object.values(selected.stack).join(' � ')}</b></div><div className="context-line"><span>Files planned</span><b>{selected.plan.file_structure?.length || '�'}</b></div></div>
        </aside></div>}
        {!selected.plan && selected.state === 'FAILED' && <div className="empty-state compact"><h3>Workflow stopped</h3><p>Check the activity timeline and make sure the LLM settings are configured in the backend environment.</p></div>}
        <div className="detail-footnote"><ShieldCheck size={14}/>Generated code stays in the configured workspace. Human approval is required before completion.</div>
      </section>}
    </main>
    {creating && <div className="modal-backdrop" onMouseDown={e => { if (e.target === e.currentTarget) setCreating(false) }}><form className="modal" onSubmit={create}><button type="button" className="modal-close" onClick={() => setCreating(false)}><X size={18}/></button><div className="eyebrow">NEW WORKFLOW</div><h2>What are we building?</h2><p>Start with a clear user story. The Planner Agent will shape it into a technical plan.</p><label>Project name<input required minLength={2} maxLength={160} value={project} onChange={e => setProject(e.target.value)} placeholder="e.g. Customer feedback portal"/></label><label>User story<textarea required minLength={20} maxLength={20000} value={story} onChange={e => setStory(e.target.value)} placeholder="Describe who needs what, why they need it, and how the finished application should behave..." rows={5}/></label><label>Constraints <span className="optional">OPTIONAL</span><textarea maxLength={8000} value={constraints} onChange={e => setConstraints(e.target.value)} placeholder="Deadline, APIs, security, deployment, or other constraints" rows={2}/></label><div className="stack-note"><Code2 size={15}/><span>Default stack: FastAPI � LangGraph � React � PostgreSQL</span></div><button className="button button-dark submit-button" disabled={busy}><Send size={15}/>{busy ? 'Creating...' : 'Create workflow'}<ArrowRight size={15}/></button></form></div>}
  </div>
}
