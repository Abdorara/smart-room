// This week's sessions as every phone of the platform sees them: base timetable + this week's changes (ops).
export const SLOTS: [string, string][] = [["08:00", "09:30"], ["09:30", "11:00"], ["11:00", "12:30"], ["13:30", "15:00"], ["15:00", "16:30"], ["16:30", "18:00"]];
export const BEFORE = 15, AFTER = 20;
export type Ses = { sig: string; d: number; s: number; kind: string; code: string; teachers: string[]; rooms: string[]; cls: string[]; status: string; makeup?: boolean };
export type Now = { y: number; m: number; d: number; wd: number; min: number };

const toMin = (hhmm: string) => +hhmm.slice(0, 2) * 60 + +hhmm.slice(3, 5);
const up = (s: string) => String(s || "").trim().toUpperCase();

export function algNow(dt = new Date()): Now {
  const p = Object.fromEntries(new Intl.DateTimeFormat("en-US", {
    timeZone: "Africa/Algiers", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", weekday: "short", hour12: false,
  }).formatToParts(dt).map((x) => [x.type, x.value]));
  return { y: +p.year, m: +p.month, d: +p.day, wd: ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].indexOf(p.weekday), min: (+p.hour % 24) * 60 + +p.minute };
}
// Same rule as the web client: Friday/Saturday already show next week.
export function weekKey(n: Now): string {
  const base = Date.UTC(n.y, n.m - 1, n.d), sun = base - (n.wd >= 5 ? n.wd - 7 : n.wd) * 864e5;
  return new Date(sun).toISOString().slice(0, 10);
}

export function week(edt: any, ops: any[]): Ses[] {
  const T: string[] = edt.teachers || [], R: string[] = (edt.rooms || []).map((r: any) => Array.isArray(r) ? r[0] : r), C: string[] = (edt.classes || []).map((c: any) => c[0]);
  const seen: Record<string, number> = {};
  const list: Ses[] = (edt.sessions || []).map((a: any[]) => {
    const [d, s, kind, code, ps, rs, cs] = a, cls = (cs || []).map((i: number) => C[i]);
    const k = `${d}.${s}.${code}.${cls.join("+")}`;
    seen[k] = (seen[k] || 0) + 1;
    return { sig: seen[k] > 1 ? `${k}#${seen[k]}` : k, d, s, kind, code, teachers: (ps || []).filter((i: number) => i >= 0).map((i: number) => T[i]), rooms: (rs || []).map((i: number) => R[i]), cls, status: "ok" };
  });
  for (const o of [...ops].sort((a, b) => a.id - b.id)) {
    const p = o.data?.p;
    for (const e of o.data?.e || []) {
      if (e.e === "x") {
        const x = list.find((z) => z.sig === e.sig), f = e.f;
        if (!x || !f) continue;
        x.status = f.status; x.d = f.d; x.s = f.s; x.rooms = f.rooms || [];
      } else if (e.e === "mk" && e.x) {
        const m = e.x;
        list.push({ sig: "m", d: m.d, s: m.s, kind: m.kind, code: m.code, teachers: p ? [p] : [], rooms: m.rooms || [], cls: m.cls || [], status: "ok", makeup: true });
      }
    }
  }
  return list;
}

export const todayIn = (list: Ses[], room: string, n: Now) =>
  list.filter((x) => x.d === n.wd && x.s >= 1 && x.s <= 6 && x.status !== "cancelled" && x.rooms.some((r) => up(r) === up(room))).sort((a, b) => a.s - b.s);

export function match(list: Ses[], room: string, tname: string, n: Now): { ok: boolean; reason?: string; ses?: Ses } {
  if (n.wd < 0 || n.wd > 4) return { ok: false, reason: "nosession" };
  const start = (x: Ses) => toMin(SLOTS[x.s - 1][0]), dist = (x: Ses) => Math.abs(n.min - start(x));
  const mine = list.filter((x) => x.d === n.wd && x.s >= 1 && x.s <= 6 && x.status !== "cancelled" && x.teachers.includes(tname)).sort((a, b) => dist(a) - dist(b));
  const here = mine.filter((x) => x.rooms.some((r) => up(r) === up(room)));
  const hit = here.find((x) => n.min >= start(x) - BEFORE && n.min <= start(x) + AFTER);
  if (hit) return { ok: true, ses: hit };
  if (here.length) return { ok: false, reason: "time", ses: here[0] };
  if (mine.length) return { ok: false, reason: "room", ses: mine[0] };
  return { ok: false, reason: "nosession" };
}
