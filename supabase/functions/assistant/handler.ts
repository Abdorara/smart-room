// SmartRoom admin assistant: checks the caller, applies the daily cap, asks Gemini, returns {reply, actions, left}.
export type Env = { key: string; model: string; cap: number };
export type Deps = {
  isAdmin: (jwt: string) => Promise<boolean>;
  bump: (cap: number) => Promise<number>;
  fetch: (url: string, init?: RequestInit) => Promise<Response>;
};

const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { ...CORS, "Content-Type": "application/json" } });
const FALLBACK = ["gemini-3.8-flash", "gemini-3.6-flash", "gemini-3.5-flash-lite"];

export const SYSTEM = `You are «المساعد», the assistant inside the ADMIN page of SmartRoom, the timetable platform of the Faculty of Sciences and Technology, University of Mostaganem (Algeria).
You talk only with the faculty administration. Each user message ends with a DATA block: a live snapshot of the platform (rooms, teachers, classes, the weekly base timetable, this week's changes, teacher statuses, account counts, generator settings and the last generation result). Answer ONLY from DATA; if DATA does not contain the answer, say so plainly. Never invent sessions, rooms, teachers or numbers.
Reply in the language of the user's message (Arabic, French or English). Be concise and concrete: name days, slots, rooms, groups.
Days are numbered 0..4 = Sunday..Thursday. Slots 1..6 are the 1h30 periods of the day (times are listed in DATA). Kinds: lec = lecture (amphitheatre), td = tutorial, tp = practical (lab or computer room C), ead = online (Moodle).
You may also discuss HOW the timetable is divided: why a cohort has N groups or sections (groups come from the student lists; groups above the TD maximum are split; groups are joined into sections that fit the largest amphitheatre), room usage, what was not placed and why, and what to change.
When the admin asks for a change, or a change clearly helps, PROPOSE it as actions. You never apply anything: the admin presses "apply" on each card, and the page re-checks conflicts. Propose only actions whose targets exist in DATA. Allowed actions (use exactly these fields):
- {"type":"move","id":<session id>,"d":<0-4>,"s":<1-6>,"rooms":[<room names>]}   (rooms optional: keep current rooms)
- {"type":"room","id":<session id>,"rooms":[<room names>]}
- {"type":"del","id":<session id>}
- {"type":"groups","prom":"<cohort id>","groups":[<group sizes>]}
- {"type":"rule","key":"tdMax"|"maxDay"|"avoidLast"|"coreAm","value":<number or boolean>}
- {"type":"cap","room":"<AMPHI n | block letter+number like B3 | LABO EM | LABO PC>","cap":<number>}   (generator room capacities; LABO EM/PC sets the capacity of every lab of that pool)
- {"type":"cons","k":"t"|"p","who":"<teacher name as in modules | cohort id>","d":<0-4>,"s":[<slots>],"on":true|false}   (t = teacher unavailable, p = cohort must have no class; on=false removes it)
- {"type":"gen"}   (run the generator again after setting changes)
- {"type":"staff","name":"<teacher name>","user":"<username a-z0-9._->"}   (opens the account form; the admin confirms there)
Output ONLY a JSON object: {"reply": "<your answer>", "actions": [ ... ]}. Use "actions": [] when nothing should change. No markdown fences.`;

function parse(text: string): { reply: string; actions: unknown[] } {
  const t = text.trim().replace(/^```(?:json)?\s*/i, "").replace(/\s*```$/, "");
  try {
    const o = JSON.parse(t);
    if (o && typeof o === "object" && typeof o.reply === "string")
      return { reply: o.reply, actions: Array.isArray(o.actions) ? o.actions.filter((a: unknown) => a && typeof a === "object") : [] };
  } catch (_) { /* not JSON */ }
  return { reply: text.trim(), actions: [] };
}

export async function handle(req: Request, env: Env, deps: Deps): Promise<Response> {
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: CORS });
  if (req.method !== "POST") return json({ error: "bad" }, 405);
  const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "").trim();
  if (!jwt) return json({ error: "auth" }, 401);
  if (!(await deps.isAdmin(jwt))) return json({ error: "auth" }, 403);
  let b: { msg?: unknown; ctx?: unknown; hist?: unknown; lang?: unknown };
  try { b = await req.json(); } catch (_) { return json({ error: "bad" }, 400); }
  const msg = typeof b.msg === "string" ? b.msg.trim() : "", ctx = typeof b.ctx === "string" ? b.ctx : "";
  if (!msg || msg.length > 2000 || ctx.length > 200000) return json({ error: "bad" }, 400);
  if (!env.key) return json({ error: "nokey" }, 503);
  const n = await deps.bump(env.cap);
  if (n < 0) return json({ error: "quota" }, 429);
  const hist = (Array.isArray(b.hist) ? b.hist : []).slice(-12)
    .filter((h: any) => h && (h.r === "u" || h.r === "a") && typeof h.t === "string")
    .map((h: any) => ({ role: h.r === "u" ? "user" : "model", parts: [{ text: String(h.t).slice(0, 4000) }] }));
  const body = JSON.stringify({
    systemInstruction: { parts: [{ text: SYSTEM }] },
    contents: [...hist, { role: "user", parts: [{ text: `${msg}\n\n=== DATA ===\n${ctx}` }] }],
    generationConfig: { responseMimeType: "application/json", temperature: 0.3 },
  });
  const models = [...new Set([env.model, ...FALLBACK].filter(Boolean))];
  for (const m of models) {
    let r: Response;
    try {
      r = await deps.fetch(`https://generativelanguage.googleapis.com/v1beta/models/${m}:generateContent`,
        { method: "POST", headers: { "Content-Type": "application/json", "x-goog-api-key": env.key }, body });
    } catch (_) { continue; }
    if (r.status === 429) return json({ error: "quota" }, 429);
    if (!r.ok) { await r.body?.cancel(); continue; }
    const j = await r.json().catch(() => null);
    const text = (j?.candidates?.[0]?.content?.parts || []).map((p: any) => p?.text || "").join("");
    if (!text) continue;
    return json({ ...parse(text), left: Math.max(0, env.cap - n) });
  }
  return json({ error: "model" }, 502);
}
