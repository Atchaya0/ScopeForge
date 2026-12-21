export interface Requirement {
  id: string; title: string; category: string; claim: string; quote: string;
  start: number; end: number; polarity: 'positive'|'negative'; reason: string;
  deliverable: boolean; decision_id: string; impact: string; question: string;
}
export interface Decision {
  id: string; label: string; state: 'resolved'|'unclear'|'missing'; reason: string;
  weight: number; points: number; critical: boolean; requirement_ids: string[];
}
export interface Question {
  decision_id: string; text: string; priority: number; level: string;
  impacts: number[]; reason: string; critical: boolean;
}
export interface Section { title: string; text: string }
export interface Analysis {
  project_type: string; confirmed: Requirement[]; unclear: Requirement[];
  missing: Decision[]; exclusions: Requirement[]; deliverables: Requirement[];
  readiness: number; breakdown: Decision[]; status: string; critical_blockers: Decision[];
  questions: Question[]; brief: Section[]; mode: 'ai'|'manual'; warnings: string[];
}
