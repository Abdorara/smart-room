const assertEquals = (a: unknown, b: unknown) => { const x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) throw new Error(`expected ${y} got ${x}`); };
import { handle, type Deps, type Env } from "./handler.ts";

const env: Env = { key: "K", model: "", cap: 100 };
const okModel = (text: string) => new Response(JSON.stringify({ candidates: [{ content: { parts: [{ text }] } }] }), { status: 200 });
function deps(over: Partial<Deps> = {}, replies: Response[] = []) {
  const calls: string[] = [];
  const d: Deps = {
    isAdmin: async (jwt) => jwt === "admin",
    bump: async () => 3,
    fetch: async (u) => { calls.push(String(u)); return replies.shift() ?? okModel('{"reply":"ok","actions":[]}'); },
    ...over,
  };
  return { d, calls };
}
const post = (body: unknown, jwt = "admin") =>
  new Request("http://x/assistant", { method: "POST", headers: { Authorization: "Bearer " + jwt, "Content-Type": "application/json" }, body: JSON.stringify(body) });
const good = { msg: "مرحبا", ctx: "DATA", hist: [{ r: "u", t: "a" }, { r: "a", t: "b" }], lang: "ar" };

Deno.test("no bearer -> 401 and no model call", async () => {
  const { d, calls } = deps();
  const r = await handle(new Request("http://x", { method: "POST", body: "{}" }), env, d);
  assertEquals(r.status, 401); assertEquals((await r.json()).error, "auth"); assertEquals(calls.length, 0);
});
Deno.test("non-admin -> 403", async () => {
  const { d, calls } = deps();
  const r = await handle(post(good, "student"), env, d);
  assertEquals(r.status, 403); assertEquals((await r.json()).error, "auth"); assertEquals(calls.length, 0);
});
Deno.test("missing key -> 503 nokey", async () => {
  const { d } = deps();
  const r = await handle(post(good), { ...env, key: "" }, d);
  assertEquals(r.status, 503); assertEquals((await r.json()).error, "nokey");
});
Deno.test("cap reached -> 429 quota", async () => {
  const { d, calls } = deps({ bump: async () => -1 });
  const r = await handle(post(good), env, d);
  assertEquals(r.status, 429); assertEquals((await r.json()).error, "quota"); assertEquals(calls.length, 0);
});
Deno.test("bad input -> 400", async () => {
  const { d } = deps();
  assertEquals((await handle(post({ ...good, msg: "x".repeat(2001) }), env, d)).status, 400);
  assertEquals((await handle(post({ ...good, ctx: "x".repeat(200001) }), env, d)).status, 400);
  assertEquals((await handle(post({ ...good, msg: "" }), env, d)).status, 400);
});
Deno.test("json reply passes through, non-array actions -> []", async () => {
  const { d, calls } = deps({}, [okModel('{"reply":"تم","actions":[{"type":"gen"}]}')]);
  const r = await handle(post(good), env, d);
  assertEquals(r.status, 200);
  const j = await r.json();
  assertEquals(j.reply, "تم"); assertEquals(j.actions, [{ type: "gen" }]); assertEquals(j.left, 97);
  assertEquals(calls[0].includes("gemini-3.8-flash:generateContent"), true);
  const { d: d2 } = deps({}, [okModel('{"reply":"x","actions":"nope"}')]);
  assertEquals((await (await handle(post(good), env, d2)).json()).actions, []);
});
Deno.test("fenced json is accepted", async () => {
  const { d } = deps({}, [okModel('```json\n{"reply":"r","actions":[]}\n```')]);
  assertEquals((await (await handle(post(good), env, d)).json()).reply, "r");
});
Deno.test("plain text reply -> reply=text", async () => {
  const { d } = deps({}, [okModel("just text")]);
  const j = await (await handle(post(good), env, d)).json();
  assertEquals(j.reply, "just text"); assertEquals(j.actions, []);
});
Deno.test("404 model -> next fallback", async () => {
  const { d, calls } = deps({}, [new Response("nf", { status: 404 }), okModel('{"reply":"f","actions":[]}')]);
  const j = await (await handle(post(good), env, d)).json();
  assertEquals(j.reply, "f"); assertEquals(calls[1].includes("gemini-3.6-flash"), true);
});
Deno.test("model errors -> 502 model; 429 from model -> quota", async () => {
  const { d } = deps({}, [new Response("e", { status: 500 }), new Response("e", { status: 500 }), new Response("e", { status: 500 })]);
  const r = await handle(post(good), env, d);
  assertEquals(r.status, 502); assertEquals((await r.json()).error, "model");
  const { d: d2 } = deps({}, [new Response("e", { status: 429 })]);
  const r2 = await handle(post(good), env, d2);
  assertEquals(r2.status, 429); assertEquals((await r2.json()).error, "quota");
});
Deno.test("OPTIONS -> 204 with CORS", async () => {
  const { d } = deps();
  const r = await handle(new Request("http://x", { method: "OPTIONS" }), env, d);
  assertEquals(r.status, 204); assertEquals(r.headers.get("Access-Control-Allow-Origin"), "*");
});
Deno.test("request body carries system, history and context", async () => {
  let sent: any = null;
  const { d } = deps({ fetch: async (_u, init) => { sent = JSON.parse(String(init?.body)); return okModel('{"reply":"x","actions":[]}'); } });
  await handle(post(good), env, d);
  assertEquals(typeof sent.systemInstruction.parts[0].text, "string");
  assertEquals(sent.contents.length, 3);
  assertEquals(sent.contents[0].role, "user"); assertEquals(sent.contents[1].role, "model");
  assertEquals(sent.contents[2].parts[0].text.includes("DATA"), true);
  assertEquals(sent.generationConfig.responseMimeType, "application/json");
});
