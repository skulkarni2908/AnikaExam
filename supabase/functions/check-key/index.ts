// Supabase Edge Function "check-key": asks Gemini to solve one flagged question
// (without telling it the key), then compares its answer with the key.
// Secrets needed: GEMINI_API_KEY. Optional: GEMINI_MODEL.
import { createClient } from "npm:@supabase/supabase-js@2";
import { encodeBase64 } from "jsr:@std/encoding@1/base64";

const SITE = "https://skulkarni2908.github.io/AnikaExam/";
const DAILY_LIMIT = 30;
// Older projects expose SUPABASE_ANON_KEY; newer ones a JSON map of publishable keys.
const ANON = Deno.env.get("SUPABASE_ANON_KEY") ??
  (() => { try { return Object.values(JSON.parse(Deno.env.get("SUPABASE_PUBLISHABLE_KEYS") ?? "{}"))[0] as string; } catch { return ""; } })();
const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const json = (b: unknown, s = 200) =>
  new Response(JSON.stringify(b), { status: s, headers: { ...CORS, "Content-Type": "application/json" } });

const PROMPT = `You are an expert MHT CET (Maharashtra) teacher for Physics, Chemistry and Mathematics.
The image shows one multiple-choice question with options (A), (B), (C), (D).
Solve it carefully yourself, step by step, then choose the single best option.
Reply ONLY with JSON: {"answer":"A|B|C|D","explanation":"..."}
The explanation is a short worked solution (3-8 steps) a Std XII student can follow; write maths in LaTeX inside $...$.
If the question cannot be answered from the image (missing figure, text cut off), use "answer":"?" and say why.`;

// Models often write LaTeX (\frac, \theta) inside JSON without doubling the backslash. Some of those
// (\f, \t, \b, \n, \r) are valid JSON escapes, so they would silently turn into control characters.
// fixTex doubles every lone backslash that starts a LaTeX command, keeping real JSON escapes.
function fixTex(t: string): string {
  let o = "";
  for (let i = 0; i < t.length; i++) {
    const c = t[i], d = t[i + 1] ?? "", e = t[i + 2] ?? "";
    if (c !== "\\") { o += c; continue; }
    if (d === "\\") { o += "\\\\"; i++; continue; }                       // already escaped
    if (d === '"' || d === "/" || (d === "u" && /^[0-9a-fA-F]{4}$/.test(t.slice(i + 2, i + 6)))) { o += c; continue; }
    if ("bfnrt".includes(d) && d !== "" && !/[a-zA-Z]/.test(e)) { o += c; continue; }  // a real \n etc.
    o += "\\\\";                                                           // LaTeX or other: make it literal
  }
  return o;
}
function readReply(txt: string): { answer?: string; explanation?: string } | null {
  let t = txt.trim().replace(/^```(?:json)?\s*/i, "").replace(/```\s*$/, "").trim();
  const a = t.indexOf("{"), b = t.lastIndexOf("}");
  if (a >= 0 && b > a) t = t.slice(a, b + 1);
  for (const cand of [fixTex(t), t]) {
    try { const o = JSON.parse(cand); if (o && typeof o === "object") return o; } catch (_) { /* try next */ }
  }
  const m = txt.match(/"answer"\s*:\s*"\s*([ABCD?])/i) ?? txt.match(/\banswer\s*(?:is|:)?\s*\(?([ABCD])\)?/i);
  if (!m) return null;
  const e = txt.match(/"explanation"\s*:\s*"([\s\S]*?)"\s*}?\s*$/);
  return { answer: m[1].toUpperCase(), explanation: e ? e[1].replace(/\\n(?![a-zA-Z])/g, "\n") : "" };
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  if (req.method !== "POST") return json({ error: "POST only" }, 405);
  try {
    const auth = req.headers.get("Authorization") ?? "";
    const sb = createClient(Deno.env.get("SUPABASE_URL")!, ANON, {
      global: { headers: { Authorization: auth } },
    });
    const { data: u } = await sb.auth.getUser();
    if (!u?.user) return json({ error: "Please sign in first." }, 401);

    const { qkey, key } = await req.json();
    if (typeof qkey !== "string" || !/^img\/[a-z0-9_-]+\.jpg$/.test(qkey)) return json({ error: "bad question id" }, 400);
    if (!/^[ABCD]$/.test(key)) return json({ error: "bad key" }, 400);

    const since = new Date(Date.now() - 864e5).toISOString();
    const { count } = await sb.from("key_checks").select("id", { count: "exact", head: true }).gte("created_at", since);
    if ((count ?? 0) >= DAILY_LIMIT) return json({ error: `Daily limit of ${DAILY_LIMIT} checks reached. Try tomorrow.` }, 429);

    const img = await fetch(SITE + qkey);
    if (!img.ok) return json({ error: "could not load the question image" }, 502);
    const b64 = encodeBase64(new Uint8Array(await img.arrayBuffer()));

    const apiKey = Deno.env.get("GEMINI_API_KEY");
    if (!apiKey) return json({ error: "GEMINI_API_KEY is not set on the server" }, 500);
    // Ask Gemini which models this key can use today, newest "flash" first (model names keep changing).
    const ver = (n: string) => parseFloat((n.match(/gemini-(\d+(?:\.\d+)?)/) ?? [])[1] ?? "0");
    let models: string[] = [];
    try {
      const lr = await fetch("https://generativelanguage.googleapis.com/v1beta/models?pageSize=200", { headers: { "x-goog-api-key": apiKey } });
      if (lr.ok) {
        const lj = await lr.json();
        // Fastest first: newest "flash-lite", then newest "flash". Old/preview/experimental names skipped.
        const names: string[] = (lj.models ?? [])
          .filter((m: { name: string; supportedGenerationMethods?: string[] }) =>
            (m.supportedGenerationMethods ?? []).includes("generateContent"))
          .map((m: { name: string }) => m.name.replace("models/", ""));
        const pick = (re: RegExp) => names.filter((n) => re.test(n)).sort((x, y) => ver(y) - ver(x));
        models = [...pick(/^gemini-[\d.]+-flash-lite$/).slice(0, 1), ...pick(/^gemini-[\d.]+-flash$/).slice(0, 2)];
      }
    } catch (_) { /* fall back below */ }
    const pinned = Deno.env.get("GEMINI_MODEL");
    if (pinned) models.unshift(pinned);
    if (!models.length) models = ["gemini-flash-latest"];
    const t0 = Date.now();
    let out: { answer?: string; explanation?: string } | null = null, used = "", lastErr = "";
    for (const m of models) {
      if (Date.now() - t0 > 90000) { lastErr += " | out of time"; break; }
      let r: Response;
      try {
      r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${m}:generateContent`, {
        signal: AbortSignal.timeout(30000),
        method: "POST",
        headers: { "Content-Type": "application/json", "x-goog-api-key": apiKey },
        body: JSON.stringify({
          contents: [{ parts: [{ text: PROMPT }, { inline_data: { mime_type: "image/jpeg", data: b64 } }] }],
          generationConfig: { responseMimeType: "application/json", temperature: 0, maxOutputTokens: 8192,
            thinkingConfig: ver(m) >= 3 ? { thinkingLevel: "low" } : { thinkingBudget: 1024 } },
        }),
      });
      } catch (e) { lastErr += ` | ${m}: ${String(e).slice(0, 60)}`; continue; }
      if (!r.ok) { lastErr += ` | ${m}: ${r.status} ${(await r.text()).replace(/\s+/g," ").slice(0, 120)}`; continue; }
      const j = await r.json();
      const txt = (j?.candidates?.[0]?.content?.parts ?? [])
        .filter((p: { thought?: boolean }) => !p.thought)
        .map((p: { text?: string }) => p.text ?? "").join("");
      out = readReply(txt);
      if (out) { used = m; break; }
      lastErr += ` | ${m}: unreadable reply (${j?.candidates?.[0]?.finishReason ?? "?"}: ${txt.replace(/\s+/g, " ").slice(0, 80)})`;
    }
    if (!out) return json({ error: "Gemini did not answer. " + lastErr }, 502);

    const ans = String(out.answer ?? "?").trim().toUpperCase().slice(0, 1);
    const row = {
      qkey, key_ans: key, gemini_ans: /^[ABCD]$/.test(ans) ? ans : null,
      agrees: ans === key, explanation: String(out.explanation ?? "").slice(0, 6000), model: used,
    };
    const ins = await sb.from("key_checks").insert(row).select("qkey,key_ans,gemini_ans,agrees,explanation,model,reviewed,created_at").single();
    return json(ins.data ?? row);
  } catch (e) {
    return json({ error: String(e).slice(0, 300) }, 500);
  }
});
