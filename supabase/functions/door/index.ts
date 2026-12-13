import { handle } from "./handler.ts";

const URL_ = Deno.env.get("SUPABASE_URL")!, SVC = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const H = { apikey: SVC, Authorization: `Bearer ${SVC}`, "Content-Type": "application/json" };
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
async function rest(path: string, init: RequestInit = {}) {
  const r = await fetch(`${URL_}/rest/v1/${path}`, { ...init, headers: { ...H, ...(init.headers || {}) } });
  return r;
}
async function rows(path: string) { const r = await rest(path); if (!r.ok) throw new Error(`${path}: ${r.status} ${await r.text()}`); return await r.json(); }
async function rpc(fn: string, body: unknown) { const r = await rest(`rpc/${fn}`, { method: "POST", body: JSON.stringify(body) }); if (!r.ok) throw new Error(`${fn}: ${r.status} ${await r.text()}`); return await r.json(); }

Deno.serve((req) => handle(req, {
  now: () => new Date(),
  getDoor: async (id) => UUID.test(id) ? (await rows(`doors?id=eq.${id}&select=id,room,token_hash,demo,active`))[0] ?? null : null,
  touchDoor: async (id) => { await rest(`doors?id=eq.${id}`, { method: "PATCH", body: JSON.stringify({ last_seen: new Date().toISOString() }), headers: { Prefer: "return=minimal" } }); },
  takeCode: (code, hash) => rpc("door_take_code", { p_code: code, p_token_hash: hash }),
  getKey: (uid) => rpc("nfc_lookup", { p_uid: uid }),
  getEdt: async () => (await rows("edt?id=eq.1&select=data"))[0]?.data ?? {},
  getOps: (wk) => rows(`ops?wk=eq.${wk}&select=id,data&order=id`),
  insertCheckin: async (row) => {
    const r = await rest("checkins", { method: "POST", body: JSON.stringify(row), headers: { Prefer: "return=minimal" } });
    if (r.status === 409) return false;
    if (!r.ok) throw new Error(`checkins: ${r.status} ${await r.text()}`);
    return true;
  },
  insertOp: async (row) => {
    const r = await rest("ops", { method: "POST", body: JSON.stringify(row), headers: { Prefer: "return=minimal" } });
    if (!r.ok) throw new Error(`ops: ${r.status} ${await r.text()}`);
  },
}));
