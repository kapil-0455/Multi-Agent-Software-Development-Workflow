import { ArrowUpRight, CalendarDays, GitBranch } from 'lucide-react'
import StateBadge from '../workflow/StateBadge'
import type { Workflow } from '../types'

export default function WorkflowCard({ workflow, onOpen }: { workflow: Workflow; onOpen: () => void }) {
  return <button className="workflow-card" onClick={onOpen}>
    <div className="card-top"><span className="card-icon"><GitBranch size={17} /></span><ArrowUpRight size={17} className="muted" /></div>
    <div className="card-title">{workflow.project_name}</div>
    <p className="card-story">{workflow.story}</p>
    <div className="card-bottom"><StateBadge state={workflow.state} /><span><CalendarDays size={13} />{new Date(workflow.updated_at).toLocaleDateString()}</span></div>
  </button>
}
