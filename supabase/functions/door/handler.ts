// SmartRoom door phone API: pair (one-time code -> door token), info (room + today's sessions), checkin (teacher tap).
import { algNow, match, SLOTS, todayIn, week, weekKey, type Ses } from "./sched.ts";

export type Door = { id: string; room: string; token_hash: string; demo: boolean; active: boolean };
export type Deps = {
  now: () => Date;
  getDoor: (id: string) => Promise<Door | null>;
  touchDoor: (id: string) => Promise<void>;
  takeCode: (code: string, tokenHash: string) => Promise<{ door: string; room: string; demo: boolean } | null>;
  getKey: (uid: string) => Promise<{ key: string; tname: string; name: string; active: boolean } | null>;
  getEdt: () => Promise<any>;
  getOps: (wk: string) => Promise<any[]>;
  insertCheckin: (row: Record<string, unknown>) => Promise<boolean>; // false when the nonce was already used
  insertOp: (row: Record<string, unknown>) => Promise<void>;
};

const CORS = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type", "Access-Control-Allow-Methods": "POST, OPTIONS" };
const json = (b: unknown, status = 200) => new Response(JSON.stringify(b), { status, headers: { ...CORS, "Content-Type": "application/json" } });
const hex = (b: ArrayBuffer | Uint8Array) => [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, "0")).join("");
const unhex = (h: string) => new Uint8Array((h.match(/../g) || []).map((x) => parseInt(x, 16)));
const isHex = (h: unknown, n: number): h is string => typeof h === "string" && h.length === n && /^[0-9a-f]+$/i.test(h);

export async function sha256Hex(s: string) { return hex(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s))); }
export async function macHex(keyHex: string, nonceHex: string, room: string) {
  const k = await crypto.subtle.importKey("raw", unhex(keyHex), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const msg = new Uint8Array([...new TextEncoder().encode("SR1"), ...unhex(nonceHex), ...new TextEncoder().encode(room)]);
  return hex(await crypto.subtle.sign("HMAC", k, msg));
}
function same(a: string, b: string) { if (a.length !== b.length) return false; let r = 0; for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i); return r === 0; }
const uuidOf = (h: string) => `${h.slice(0, 8)}-${h.slice(8, 12)}-${h.slice(12, 16)}-${h.slice(16, 20)}-${h.slice(20)}`.toLowerCase();
const sesOut = (x?: Ses) => x && { code: x.code, kind: x.kind, s: x.s, start: SLOTS[x.s - 1]?.[0], end: SLOTS[x.s - 1]?.[1], rooms: x.rooms, cls: x.cls, teachers: x.teachers, ...(x.makeup ? { makeup: true } : {}) };

async function door(deps: Deps, b: any): Promise<Door | null> {
  if (typeof b.door !== "string" || typeof b.token !== "string") return null;
  const d = await deps.getDoor(b.door);
  if (!d || !d.active || !same(d.token_hash, await sha256Hex(b.token))) return null;
  return d;
}

export async function handle(req: Request, deps: Deps): Promise<Response> {
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: CORS });
  if (req.method !== "POST") return json({ error: "bad" }, 405);
  let b: any;
  try { b = await req.json(); } catch (_) { return json({ error: "bad" }, 400); }
  try {
    if (b.action === "pair") {
      if (typeof b.code !== "string" || !/^[a-z0-9]{6,12}$/i.test(b.code.trim())) return json({ error: "code" }, 400);
      const token = hex(crypto.getRandomValues(new Uint8Array(32)));
      const r = await deps.takeCode(b.code.trim(), await sha256Hex(token));
      return r ? json({ ...r, token }) : json({ error: "code" }, 404);
    }
    if (b.action === "info") {
      const d = await door(deps, b);
      if (!d) return json({ error: "door" }, 403);
      await deps.touchDoor(d.id);
      const n = algNow(deps.now());
      const list = week(await deps.getEdt(), await deps.getOps(weekKey(n)));
      return json({ room: d.room, demo: d.demo, now: { wd: n.wd, min: n.min }, slots: SLOTS, today: todayIn(list, d.room, n).map(sesOut) });
    }
    if (b.action === "checkin") {
      const d = await door(deps, b);
      if (!d) return json({ error: "door" }, 403);
      if (!isHex(b.nonce, 32) || !isHex(b.uid, 32) || !isHex(b.mac, 64)) return json({ error: "bad" }, 400);
      await deps.touchDoor(d.id);
      const nonce = b.nonce.toLowerCase(), uid = uuidOf(b.uid), n = algNow(deps.now());
      const k = await deps.getKey(uid);
      const log = (row: Record<string, unknown>) => deps.insertCheckin({ door: d.id, room: d.room, uid: k ? uid : null, demo: d.demo, nonce, ...row });
      const out = { room: d.room, demo: d.demo };
      if (!k) { await log({ ok: false, reason: "unknown" }); return json({ ...out, ok: false, reason: "unknown" }); }
      const who = { teacher: k.tname, name: k.name || k.tname };
      if (!same(await macHex(k.key, nonce, d.room), b.mac.toLowerCase())) { await log({ ok: false, reason: "sig", tname: k.tname }); return json({ ...out, ...who, ok: false, reason: "sig" }); }
      if (!k.active) { await log({ ok: false, reason: "inactive", tname: k.tname }); return json({ ...out, ...who, ok: false, reason: "inactive" }); }
      const wk = weekKey(n), m = match(week(await deps.getEdt(), await deps.getOps(wk)), d.room, k.tname, n);
      const ok = d.demo || m.ok, reason = ok ? null : m.reason;
      if (!(await log({ ok, reason, tname: k.tname, code: m.ses?.code ?? null, slot: m.ses?.s ?? null }))) return json({ ...out, ...who, ok: false, reason: "replay" });
      if (ok && !d.demo && m.ses) {
        await deps.insertOp({ wk, author: uid, data: { p: k.tname, e: [
          { e: "st", v: "present", why: null },
          { e: "n", cls: m.ses.cls, k: "ok", type: "arrived", a: { p: k.tname, c: m.ses.code, s: m.ses.s, r: [d.room] } },
        ] } });
      }
      return json({ ...out, ...who, ok, ...(reason ? { reason } : {}), ses: sesOut(m.ses) });
    }
    return json({ error: "bad" }, 400);
  } catch (e) {
    console.error(e);
    return json({ error: "server" }, 500);
  }
}
