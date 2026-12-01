import { useState } from 'react'

export default function ReviewPanel({ onSubmit, busy, allowPlanRevision = false }: { onSubmit: (decision: string, feedback: string) => void; busy: boolean; allowPlanRevision?: boolean }) {
  const [feedback, setFeedback] = useState('')
  return <section className="review-box">
    <div><span className="eyebrow">HUMAN REVIEW</span><h3>Your decision</h3><p>Review the plan and implementation before accepting this workflow.</p></div>
    <textarea value={feedback} onChange={e => setFeedback(e.target.value)} placeholder="Add specific feedback for requested changes..." rows={3} />
    <div className="review-actions">
      <button className="button button-dark" disabled={busy} onClick={() => onSubmit('approve', '')}>Approve</button>
      <button className="button button-light" disabled={busy || !feedback.trim()} onClick={() => onSubmit('request_changes', feedback)}>Request changes</button>
      {allowPlanRevision && <button className="button button-light" disabled={busy || !feedback.trim()} onClick={() => onSubmit('revise_plan', feedback)}>Revise plan</button>}
      <button className="button button-quiet" disabled={busy || !feedback.trim()} onClick={() => onSubmit('reject', feedback)}>Reject</button>
    </div>
  </section>
}
