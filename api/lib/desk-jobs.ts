/* One lifecycle for every request the cloud maker works on (Fiverr packs, work videos, lead requests).
   Manav, 17 Dec 2026: "I asked for a video 4 hrs back it says and still being made? ... need to be thoroughly checked and solved
   with perfect code and logic." The cause was a request type with no worker behind it, shown to him as "being made".
   Rules this module enforces:
   - A request shows "Queued" with the time of the next maker run until a run claims it. It shows "Being made" only while a run
     holds it and keeps beating (beatAt). Nothing is ever called "being made" on hope.
   - A run claims a job (status making, run id, attempt + 1). A job whose run stopped beating for STALE_MIN is handed to the next
     run; after MAX_ATTEMPTS it fails with a plain reason and the requester and Manav are told.
   - A queued job that two runs of its worker have passed without claiming is "late": the desk shows it and tells Manav once, so a broken
     worker is visible within hours, not discovered by him.
   - Only the run that holds a job can finish it, so two runs never deliver the same job twice. */

export type Json = Record<string, any>;

/* Who works each kind of request, and when (India time; India has no daylight saving, so +5:30 is exact).
   - maker: scheduled task "Cloud: Indi IT lead material maker", every 2 hours at minute 7 (00:07, 02:07 ... India time) (lead pictures, PDFs and
     videos, Fiverr packs, work videos)
   - coach: scheduled task "Chrome: Indi IT WhatsApp sales coach", hourly at minute 17, 9:17 am to 2:17 am India time ("Read chat and
     help" requests; needs Manav's laptop on)
   Keep these in step with the tasks if their schedules ever change. */
export const WORKERS = {
  maker: { name: "the cloud maker", minute: 7, hours: [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22] },
  coach: { name: "the WhatsApp coach", minute: 17, hours: [0, 1, 2, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23] },
};
export type Worker = keyof typeof WORKERS;
const OFF = 330 * 60_000;
export const STALE_MIN = 50;      // a run that has not beaten for this long is treated as stopped
export const MAX_ATTEMPTS = 2;    // runs that may try one job before it fails
export const GRACE_MIN = 20;      // a run may start a little late; allow this before calling a job late

/** Start times (epoch ms) of the worker's next n runs at or after `from`. */
export function runsAfter(w: Worker, from: number, n = 2): number[] {
  const { minute, hours } = WORKERS[w]; const out: number[] = [];
  const local = from + OFF; let day = Math.floor(local / 86_400_000) * 86_400_000;
  while (out.length < n) {
    for (const h of hours) { const t = day + h * 3_600_000 + minute * 60_000; if (t >= local && out.length < n) out.push(t - OFF); }
    day += 86_400_000;
  }
  return out;
}
export const nextRun = (w: Worker, now = Date.now()) => runsAfter(w, now, 1)[0];

export type JobState = "queued" | "making" | "stalled" | "late" | "done" | "failed" | "cancelled" | "draft";
export interface JobView { state: JobState; label: string; nextRunAt?: string; since?: string; step?: string; late: boolean }

const ms = (s: any) => Date.parse(String(s || "")) || 0;
const cap = (x: string) => x.charAt(0).toUpperCase() + x.slice(1);
export const istTime = (t: number) => new Date(t).toLocaleString("en-US", { timeZone: "Asia/Kolkata", hour: "numeric", minute: "2-digit", weekday: "short" }).replace(",", "");

/** Whether a queued job has been passed over by two maker runs (plus grace). */
export function isLate(j: Json, w: Worker, now = Date.now()): boolean {
  if (j.status !== "open") return false;
  const asked = ms(j.askedAt || j.at);
  if (!asked) return false;
  const runs = runsAfter(w, asked, 2);
  return now > runs[1] + GRACE_MIN * 60_000;
}
export function isStale(j: Json, now = Date.now()): boolean {
  return j.status === "making" && now - (ms(j.beatAt) || ms(j.startedAt)) > STALE_MIN * 60_000;
}

/** What the desk shows for a job, from its stored fields only. */
export function jobView(j: Json, w: Worker, now = Date.now()): JobView {
  const next = nextRun(w, now), who = WORKERS[w].name;
  if (j.status === "done") return { state: "done", label: "Ready", late: false };
  if (j.status === "failed") return { state: "failed", label: "Could not be made" + (j.why || j.note ? ": " + (j.why || j.note) : ""), late: false };
  if (j.status === "cancelled") return { state: "cancelled", label: "Cancelled", late: false };
  if (j.status === "draft") return { state: "draft", label: "Draft: add files and tap Make", late: false };
  if (j.status === "making" && !isStale(j, now)) return { state: "making", label: "Being made since " + istTime(ms(j.startedAt)) + (j.step ? ": " + j.step : ""), since: j.startedAt, step: j.step, late: false };
  if (j.status === "making") return { state: "stalled", label: "The run making it stopped. " + cap(who) + " picks it up again at " + istTime(next) + " India time" + ((j.attempt || 1) >= MAX_ATTEMPTS ? ", or it is marked failed" : ""), nextRunAt: new Date(next).toISOString(), late: (j.attempt || 1) >= MAX_ATTEMPTS };
  const late = isLate(j, w, now);
  return { state: late ? "late" : "queued", label: late ? "Late: " + who + " has passed it twice without starting it. Manav has been told." : "Queued: " + who + " starts it at " + istTime(next) + " India time", nextRunAt: new Date(next).toISOString(), late };
}

/** A run asks for a job. Returns an error string when it may not have it. Mutates j. */
export function jobClaim(j: Json, run: string, now = Date.now()): string {
  if (!run || run.length < 4) return "run id missing";
  if (j.status === "making" && j.run === run) { j.beatAt = new Date(now).toISOString(); return ""; }
  if (!(j.status === "open" || isStale(j, now))) return "not open (status " + j.status + ")";
  const attempt = (j.attempt || 0) + 1;
  if (attempt > MAX_ATTEMPTS) {
    j.status = "failed"; j.why = "The maker started it " + MAX_ATTEMPTS + " times and stopped both times. Ask again, or tell Manav."; j.doneAt = new Date(now).toISOString();
    return "too many attempts";
  }
  Object.assign(j, { status: "making", run, attempt, startedAt: new Date(now).toISOString(), beatAt: new Date(now).toISOString(), step: "Started" });
  return "";
}
/** The holding run reports progress. */
export function jobBeat(j: Json, run: string, step: string, now = Date.now()): string {
  if (j.status !== "making" || j.run !== run) return "not held by this run";
  j.beatAt = new Date(now).toISOString(); j.step = String(step || "").slice(0, 120);
  return "";
}
/** The holding run finishes. A job still open (never claimed) may also be finished, for runs written before claims existed. */
export function jobFinish(j: Json, run: string, ok: boolean, now = Date.now()): string {
  if (j.status === "making" && j.run && run && j.run !== run) return "held by another run";
  if (!(j.status === "making" || j.status === "open")) return "not open (status " + j.status + ")";
  j.status = ok ? "done" : "failed"; j.doneAt = new Date(now).toISOString(); j.beatAt = j.doneAt;
  return "";
}
/** Sweep on read: a stalled job out of attempts fails now (so nobody waits on it). Returns true when it changed. */
export function jobSweep(j: Json, now = Date.now()): boolean {
  if (isStale(j, now) && (j.attempt || 1) >= MAX_ATTEMPTS) {
    j.status = "failed"; j.doneAt = new Date(now).toISOString();
    j.why = "The maker started it " + (j.attempt || 1) + " times and stopped each time" + (j.step ? " (last step: " + j.step + ")" : "") + ". Ask again, or tell Manav.";
    return true;
  }
  return false;
}
