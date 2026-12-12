import { handle } from "./handler.ts";

const URL_ = Deno.env.get("SUPABASE_URL")!, SVC = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, ANON = Deno.env.get("SUPABASE_ANON_KEY")!;

// The caller must be a signed-in, active admin (checked server-side with the service role).
async function isAdmin(jwt: string): Promise<boolean> {
  const u = await fetch(`${URL_}/auth/v1/user`, { headers: { Authorization: `Bearer ${jwt}`, apikey: ANON } });
  if (!u.ok) return false;
  const id = (await u.json())?.id;
  if (!id) return false;
  const r = await fetch(`${URL_}/rest/v1/staff?select=uid&uid=eq.${encodeURIComponent(id)}&role=eq.admin&active=eq.true`,
    { headers: { apikey: SVC, Authorization: `Bearer ${SVC}` } });
  return r.ok && (await r.json()).length === 1;
}
async function bump(cap: number): Promise<number> {
  const r = await fetch(`${URL_}/rest/v1/rpc/ai_bump`, {
    method: "POST", headers: { apikey: SVC, Authorization: `Bearer ${SVC}`, "Content-Type": "application/json" },
    body: JSON.stringify({ p_cap: cap }),
  });
  return r.ok ? Number(await r.json()) : -1;
}

Deno.serve((req) =>
  handle(req, { key: Deno.env.get("GEMINI_API_KEY") || "", model: Deno.env.get("GEMINI_MODEL") || "", cap: 100 },
    { isAdmin, bump, fetch: (u, i) => fetch(u, i) }));
