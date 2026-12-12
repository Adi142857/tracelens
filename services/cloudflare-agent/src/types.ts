export interface Env {
  TRACE_LENS_AGENT: DurableObjectNamespace;
  AI_ENGINE_URL: string;
  AI_ENGINE_SECRET: string;
}

export interface InvestigationInput {
  incident_id: string;
  question: string;
  service?: string;
  time_range_minutes?: number;
}

export interface InvestigationResult {
  incident_id: string;
  status: string;
  root_cause: string;
  confidence: number;
  evidence: Array<{ source: string; detail: string; observed_at?: string | null }>;
  recommendations: string[];
}
