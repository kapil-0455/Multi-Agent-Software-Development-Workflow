export type Event = { from_state: string | null; to_state: string; actor: string; details: Record<string, unknown>; created_at: string }
export type Review = { decision: string; feedback: string; created_at: string }
export type Workflow = {
  id: string; project_name: string; story: string; constraints: string; stack: Record<string, string>
  state: string; iteration: number; plan: Plan | null; feedback: string; events: Event[]; reviews: Review[]
  created_at: string; updated_at: string
}
export type Plan = {
  summary: string; requirements: Record<string, string[]>; stack: Record<string, string>
  architecture: Record<string, unknown>; data_model: Record<string, unknown>[]; api_design: Record<string, unknown>[]
  file_structure: string[]; tasks: { id: string; name: string; description: string; dependencies: string[]; acceptance_criteria: string[] }[]
  testing_strategy: Record<string, unknown>; edge_cases: string[]; acceptance_criteria: string[]
}
