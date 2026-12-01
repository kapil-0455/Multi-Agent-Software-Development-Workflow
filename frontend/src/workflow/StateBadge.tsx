const labels: Record<string, string> = {
  STORY_RECEIVED: 'Story received', PLANNING: 'Planning', PLAN_READY: 'Plan ready', PLAN_REVIEW: 'Plan approved',
  IMPLEMENTATION: 'Ready to build', TESTING: 'Testing', REVIEW_PENDING: 'Needs review', REVISION_REQUIRED: 'Changes requested',
  PLAN_REVISION_REQUIRED: 'Plan changes', APPROVED: 'Approved', MERGED: 'Merged', FAILED: 'Failed', CANCELLED: 'Cancelled',
}

export default function StateBadge({ state }: { state: string }) {
  return <span className={`badge badge-${state.toLowerCase()}`}><i />{labels[state] || state.replaceAll('_', ' ')}</span>
}
