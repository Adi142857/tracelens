import { Agent } from "agents";
import type { Env, InvestigationInput, InvestigationResult } from "./types";

type AgentState = {
  status: "idle" | "running" | "completed" | "failed";
  lastIncidentId?: string;
  lastResult?: InvestigationResult;
  error?: string;
};

export class TraceLensAgent extends Agent<Env, AgentState> {
  initialState: AgentState = { status: "idle" };

  async investigate(input: InvestigationInput): Promise<InvestigationResult> {
    this.setState({ ...this.state, status: "running", lastIncidentId: input.incident_id, error: undefined });
    try {
      const response = await fetch(`${this.env.AI_ENGINE_URL}/api/v1/investigations`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-Internal-Secret": this.env.AI_ENGINE_SECRET,
        },
        body: JSON.stringify({
          ...input,
          service: input.service ?? "checkout",
          time_range_minutes: input.time_range_minutes ?? 30,
        }),
      });

      if (!response.ok) {
        throw new Error(`AI engine returned HTTP ${response.status}: ${await response.text()}`);
      }

      const result = (await response.json()) as InvestigationResult;
      this.setState({ status: "completed", lastIncidentId: input.incident_id, lastResult: result });
      return result;
    } catch (error) {
      const message = error instanceof Error ? error.message : "Unknown investigation error";
      this.setState({ status: "failed", lastIncidentId: input.incident_id, error: message });
      throw error;
    }
  }
}
