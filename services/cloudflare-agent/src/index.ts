import { routeAgentRequest } from "agents";
import { TraceLensAgent } from "./agent";
import type { Env, InvestigationInput } from "./types";

export { TraceLensAgent };

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const url = new URL(request.url);

    if (url.pathname === "/health") {
      return Response.json({ status: "ok", service: "tracelens-cloudflare-agent" });
    }

    if (url.pathname === "/api/investigations" && request.method === "POST") {
      const input = (await request.json()) as InvestigationInput;
      if (!input.incident_id || !input.question) {
        return Response.json({ error: "incident_id and question are required" }, { status: 400 });
      }
      // The SDK's standard Agent route is used below; clients should address the
      // Durable Object Agent and invoke its `investigate` method via Agent RPC.
      return Response.json(
        { error: "Invoke the TraceLensAgent `investigate` method through the Agents SDK client route.", agent: "TraceLensAgent", input },
        { status: 501 },
      );
    }

    const agentResponse = await routeAgentRequest(request, env);
    return agentResponse ?? new Response("Not found", { status: 404 });
  },
};
