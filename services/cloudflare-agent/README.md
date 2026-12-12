# Cloudflare Agent

This Worker uses the Cloudflare Agents SDK. The `TraceLensAgent` is a Durable Object-backed Agent with persistent state and an `investigate` method that calls the Python AI engine over authenticated HTTP.

The Agent SDK exposes Agent methods over its standard Agent route protocol. For a production client, connect to the Agent using the documented Agents SDK client/route convention, then invoke `investigate` as a callable Agent method. The plain Worker `/health` route is available for health checks.

Configure `AI_ENGINE_SECRET` as a Wrangler secret. `AI_ENGINE_URL` is configured in `wrangler.jsonc` for local development and should point to the deployed HTTPS Python service in production.
