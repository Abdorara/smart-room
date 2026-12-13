const eq = (a: unknown, b: unknown) => { const x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) throw new Error(`expected ${y} got ${x}`); };
import { handle, macHex, sha256Hex, type Deps } from "./handler.ts";
import { algNow, week, weekKey } from "./sched.ts";

const KEY = "000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f";
const NONCE = "000102030405060708090a0b0c0d0e0f";
const UID = "11111111-2222-3333-4444-555555555555", UIDHEX = UID.replace(/-/g, "");
const EDT = {
  teachers: ["Bendani", "Souag"], rooms: [["B8", 40, "room"], "A1"], classes: [["2A ING ELT", "2ème ING", 34], ["M1 ER", "M1", 20]],
  sessions: [[0, 1, "td", "ANUM1", [0], [0], [0]], [0, 3, "lec", "PS", [1], [1], [0, 1]], [1, 2, "td", "ANUM1", [0], [0], [0]]],
};
// Algiers is UTC+1: Sunday 2026-12-13 08:05 local = 07:05Z
const at = (iso: string) => () => new Date(iso);
type St = { ops: any[]; checkins: any[]; doors: Record<string, any>; touched: number; codes: Record<string, any>; weekOps: any[] };
async function mk(over: Partial<Deps> = {}, st: Partial<St> = {}) {
  const S: St = { ops: [], checkins: [], doors: {}, touched: 0, codes: { ABCD2345: { room: "B8", demo: false } }, weekOps: [], ...st };
  const th = await sha256Hex("tok");
  S.doors.d1 ??= { id: "d1", room: "B8", token_hash: th, demo: false, active: true };
  S.doors.d2 ??= { id: "d2", room: "A1", token_hash: th, demo: false, active: true };
  S.doors.d3 ??= { id: "d3", room: "B8", token_hash: th, demo: true, active: true };
  S.doors.d4 ??= { id: "d4", room: "B8", token_hash: th, demo: false, active: false };
  const deps: Deps = {
    now: at("2026-12-13T07:05:00Z"),
    getDoor: async (id) => S.doors[id] ?? null,
    touchDoor: async () => { S.touched++; },
    takeCode: async (code, hash) => { const c = S.codes[code.toUpperCase()]; if (!c) return null; delete S.codes[code.toUpperCase()]; S.doors.new = { id: "new", room: c.room, token_hash: hash, demo: c.demo, active: true }; return { door: "new", room: c.room, demo: c.demo }; },
    getKey: async (uid) => uid === UID ? { key: KEY, tname: "Bendani", name: "Ahmed BENDANI", active: true } : null,
    getEdt: async () => EDT,
    getOps: async (_wk) => S.weekOps,
    insertCheckin: async (row) => { if (S.checkins.some((c) => c.nonce === row.nonce)) return false; S.checkins.push(row); return true; },
    insertOp: async (row) => { S.ops.push(row); },
    ...over,
  };
  return { deps, S };
}
const req = (body: unknown) => new Request("http://x/door", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
const tap = async (door: string, room: string, extra: Record<string, unknown> = {}) =>
  ({ action: "checkin", door, token: "tok", nonce: NONCE, uid: UIDHEX, mac: await macHex(KEY, NONCE, room), ...extra });
const run = async (deps: Deps, body: unknown) => { const r = await handle(req(body), deps); return { status: r.status, j: await r.json() }; };

Deno.test("mac vector shared with the Android app", async () => {
  eq(await macHex(KEY, NONCE, "B8"), "f30eced8c14f7ee3965f11b394232023220de73b30ecf2386983160cd235ab9d");
  eq(await macHex(KEY, NONCE, "AMPHI 1"), "863175d8c3aa52d313f02c5f3526571cd38328b8806d788756987675d85beac6");
});
Deno.test("algiers clock and week key", () => {
  const n = algNow(new Date("2026-12-13T07:05:00Z")); eq([n.wd, n.min], [0, 485]);
  eq(weekKey(n), "2026-12-13");
  eq(weekKey(algNow(new Date("2026-12-18T10:00:00Z"))), "2026-12-20"); // Friday -> next week
  eq(weekKey(algNow(new Date("2026-12-16T23:30:00Z"))), "2026-12-13"); // Thu 00:30 local
});
Deno.test("pair: good code gives a token stored as a hash; bad code 404", async () => {
  const { deps, S } = await mk();
  const r = await run(deps, { action: "pair", code: "abcd2345" });
  eq(r.status, 200); eq([r.j.door, r.j.room, r.j.demo], ["new", "B8", false]);
  eq(S.doors.new.token_hash, await sha256Hex(r.j.token)); eq(r.j.token.length, 64);
  eq((await run(deps, { action: "pair", code: "abcd2345" })).status, 404);
});
Deno.test("info: bad token / inactive door 403; good gives today's sessions in the room", async () => {
  const { deps, S } = await mk();
  eq((await run(deps, { action: "info", door: "d1", token: "nope" })).status, 403);
  eq((await run(deps, { action: "info", door: "d4", token: "tok" })).status, 403);
  const r = await run(deps, { action: "info", door: "d1", token: "tok" });
  eq(r.status, 200); eq(r.j.room, "B8"); eq(r.j.today.map((x: any) => [x.s, x.code, x.teachers, x.cls]), [[1, "ANUM1", ["Bendani"], ["2A ING ELT"]]]);
  eq(r.j.now, { wd: 0, min: 485 }); eq(S.touched, 1);
});
Deno.test("checkin in time and room -> present + arrived notification + log", async () => {
  const { deps, S } = await mk();
  const r = await run(deps, await tap("d1", "B8"));
  eq(r.status, 200); eq([r.j.ok, r.j.teacher, r.j.name, r.j.room, r.j.ses.code, r.j.ses.s], [true, "Bendani", "Ahmed BENDANI", "B8", "ANUM1", 1]);
  eq(S.ops.length, 1); eq(S.ops[0].wk, "2026-12-13"); eq(S.ops[0].author, UID);
  eq(S.ops[0].data, { p: "Bendani", e: [{ e: "st", v: "present", why: null }, { e: "n", cls: ["2A ING ELT"], k: "ok", type: "arrived", a: { p: "Bendani", c: "ANUM1", s: 1, r: ["B8"] } }] });
  eq([S.checkins[0].ok, S.checkins[0].tname, S.checkins[0].code, S.checkins[0].nonce], [true, "Bendani", "ANUM1", NONCE]);
});
Deno.test("window: 15 min before ok, 25 min after refused (time)", async () => {
  const a = await mk({ now: at("2026-12-13T06:45:00Z") });
  eq((await run(a.deps, await tap("d1", "B8"))).j.ok, true);
  const b = await mk({ now: at("2026-12-13T07:25:00Z") });
  const r = await run(b.deps, await tap("d1", "B8"));
  eq([r.j.ok, r.j.reason], [false, "time"]); eq(b.S.ops.length, 0); eq(b.S.checkins[0].ok, false);
});
Deno.test("other room -> refused (room) with where the session is", async () => {
  const { deps, S } = await mk();
  const r = await run(deps, await tap("d2", "A1"));
  eq([r.j.ok, r.j.reason, r.j.ses?.rooms], [false, "room", ["B8"]]); eq(S.ops.length, 0);
});
Deno.test("bad signature, unknown phone, replay", async () => {
  const a = await mk();
  const r1 = await run(a.deps, await tap("d1", "B8", { mac: await macHex(KEY, NONCE, "A1") }));
  eq([r1.j.ok, r1.j.reason], [false, "sig"]); eq(a.S.ops.length, 0);
  const b = await mk();
  const r2 = await run(b.deps, await tap("d1", "B8", { uid: "99".repeat(16) }));
  eq([r2.j.ok, r2.j.reason], [false, "unknown"]);
  const c = await mk();
  await run(c.deps, await tap("d1", "B8"));
  const r3 = await run(c.deps, await tap("d1", "B8"));
  eq([r3.j.ok, r3.j.reason], [false, "replay"]); eq(c.S.ops.length, 1);
});
Deno.test("demo door: ok at any time, nothing written to ops", async () => {
  const { deps, S } = await mk({ now: at("2026-12-19T21:00:00Z") });
  const r = await run(deps, await tap("d3", "B8"));
  eq([r.j.ok, r.j.demo, r.j.teacher], [true, true, "Bendani"]); eq(S.ops.length, 0); eq(S.checkins[0].demo, true);
});
Deno.test("this week's changes: moved, cancelled, make-up", async () => {
  const moved = [{ id: 1, data: { p: "Bendani", e: [{ e: "x", sig: "0.1.ANUM1.2A ING ELT", f: { status: "ok", d: 0, s: 4, rooms: ["A1"], from: { d: 0, s: 1 } } }] } }];
  const a = await mk({ now: at("2026-12-13T12:35:00Z") }, { weekOps: moved });
  eq((await run(a.deps, await tap("d2", "A1"))).j.ok, true);
  const b = await mk({}, { weekOps: moved });
  eq((await run(b.deps, await tap("d1", "B8"))).j.ok, false);
  const cancelled = [{ id: 2, data: { p: "Bendani", e: [{ e: "x", sig: "0.1.ANUM1.2A ING ELT", f: { status: "cancelled", d: 0, s: 1, rooms: ["B8"] } }] } }];
  const c = await mk({}, { weekOps: cancelled });
  eq((await run(c.deps, await tap("d1", "B8"))).j.reason, "nosession");
  const mkup = [{ id: 3, data: { p: "Bendani", e: [{ e: "mk", x: { d: 0, s: 5, kind: "td", code: "ANUM1", rooms: ["A1"], cls: ["2A ING ELT"] } }] } }];
  const d = await mk({ now: at("2026-12-13T14:02:00Z") }, { weekOps: mkup });
  const r = await run(d.deps, await tap("d2", "A1"));
  eq([r.j.ok, r.j.ses.s, r.j.ses.makeup], [true, 5, true]);
});
Deno.test("duplicate sessions get #2 signatures like the web client", () => {
  const e = { ...EDT, sessions: [[0, 1, "td", "X", [0], [0], [0]], [0, 1, "td", "X", [0], [1], [0]]] };
  eq(week(e, []).map((x) => x.sig), ["0.1.X.2A ING ELT", "0.1.X.2A ING ELT#2"]);
});
Deno.test("bad input -> 400; unknown action -> 400; OPTIONS 204", async () => {
  const { deps } = await mk();
  eq((await run(deps, { action: "checkin", door: "d1", token: "tok", nonce: "zz", uid: UIDHEX, mac: "00" })).status, 400);
  eq((await run(deps, { action: "dance" })).status, 400);
  eq((await handle(new Request("http://x", { method: "OPTIONS" }), deps)).status, 204);
});
