// Generated from the Offscreen app's own source reader, so a source that passes here is one the app
// accepts. Change it there, never here. Needs Node 22.15 or later and nothing else.
var __defProp = Object.defineProperty;
var __getOwnPropNames = Object.getOwnPropertyNames;
var __esm = (fn, res, err) => function __init() {
  if (err) throw err[0];
  try {
    return fn && (res = (0, fn[__getOwnPropNames(fn)[0]])(fn = 0)), res;
  } catch (e) {
    throw err = [e], e;
  }
};
var __export = (target, all) => {
  for (var name in all)
    __defProp(target, name, { get: all[name], enumerable: true });
};

var init_types = __esm({
  "src/catalogue/types.ts"() {
    "use strict";
  }
});

var init_density = __esm({
  "src/overlays/density.ts"() {
    "use strict";
  }
});

var init_parse = __esm({
  "src/overlays/parse.ts"() {
    "use strict";
    init_types();
    init_density();
  }
});

var MIN_RATE, MAX_RATE;
var init_types2 = __esm({
  "src/sync/types.ts"() {
    "use strict";
    init_parse();
    MIN_RATE = 0.9;
    MAX_RATE = 1.1;
  }
});

function toMs(stamp) {
  const match = TIMESTAMP.exec(stamp ?? "");
  if (!match) return null;
  const [, hours = "0", minutes, seconds, ms] = match;
  return ((Number(hours) * 60 + Number(minutes)) * 60 + Number(seconds)) * 1e3 + Number(ms);
}
function idsProblem(ids) {
  if (!isObject(ids) || !Object.values(ids).every(text2)) return true;
  if ("wikidata" in ids && !/^Q\d+$/.test(ids.wikidata)) return true;
  return "imdb" in ids && !/^tt\d+$/.test(ids.imdb);
}
function fitsProblem(others, refDurationMs) {
  if (!Array.isArray(others)) return true;
  return others.some((other) => {
    if (!isObject(other) || !text2(other.label) || !whole(other.durationMs)) return true;
    const { durationMs, segments } = other;
    if (durationMs <= 0 || !Array.isArray(segments) || segments.length === 0) return true;
    let at = 0;
    let ref = 0;
    return segments.some((seg) => {
      if (!isObject(seg)) return true;
      const { startMs, endMs, refStartMs, rate = 1 } = seg;
      if (!whole(startMs) || !whole(endMs) || !whole(refStartMs)) return true;
      if (typeof rate !== "number" || !(rate >= MIN_RATE && rate <= MAX_RATE)) return true;
      if (startMs < at || endMs <= startMs || refStartMs < ref) return true;
      at = endMs;
      ref = Math.round(refStartMs + (endMs - startMs) * rate);
      return at > durationMs || ref > refDurationMs;
    });
  });
}
function manifestProblem(m) {
  if (!isObject(m)) return "bad-manifest";
  const { work, release, provenance: by, credits, rights, densities, kind } = m;
  if (Array.isArray(densities) && densities.includes("extended")) return "extended";
  const recorded = kind === "narration-pack" || kind === "described-audio";
  const valid = m.schema === 1 && text2(m.id) && SLUG.test(m.id) && whole(m.revision) && m.revision >= 1 && KINDS.includes(kind) && text2(m.language) && MANIFEST_LANGUAGE.test(m.language) && filled(work) && text2(work.title) && (work.kind === "film" || work.kind === "episode" && filled(work.series) && text2(work.series.title) && whole(work.series.season) && whole(work.series.episode)) && (!("year" in work) || whole(work.year)) && !idsProblem(work.ids ?? {}) && filled(release) && text2(release.label) && whole(release.durationMs) && release.durationMs > 0 && (!("sha256" in release) || SHA256.test(String(release.sha256))) && (!("label" in m) || text2(m.label)) && (!("alsoFits" in m) || !fitsProblem(m.alsoFits, release.durationMs)) && filled(by) && SCRIPT_BY.includes(by.script) && VOICE_BY.includes(by.voice) && filled(credits) && text2(credits.method) && CREDIT_ROLES.every((role) => names(credits[role] ?? [])) && (!recorded || Array.isArray(credits.narrators) && credits.narrators.length > 0) && filled(rights) && text2(rights.licence) && text2(rights.attribution) && Array.isArray(densities) && densities.length > 0 && densities.every((d) => TIERS.includes(d)) && (kind !== "narration-pack" || filled(m.clips) && filled(m.voice)) && (kind !== "described-audio" || filled(m.audio) && whole(m.audio.durationMs) && filled(m.voice));
  if (!valid) return "bad-manifest";
  if (by.voice === "on-device" !== (kind === "description-script")) return "wrong-voice";
  if (!Array.isArray(credits.writers) || credits.writers.length === 0) return "no-writers";
  return null;
}
function cuesProblem(m, cues) {
  const seen = /* @__PURE__ */ new Set();
  for (const [i, cue] of cues.entries()) {
    if (!SLUG.test(cue.id) || seen.has(cue.id)) return "bad-cue-id";
    seen.add(cue.id);
    if (cue.endMs > m.release.durationMs) return "past-the-end";
    if (!m.densities.includes(cue.tier)) return "tier-not-listed";
    if ((cues[i + 1]?.startMs ?? Infinity) < cue.endMs) return "overlapping-cues";
  }
  if (m.kind !== "narration-pack") return null;
  const clips = m.clips;
  const fits = (cue) => {
    const clip = clips[cue.id];
    return isObject(clip) && typeof clip.file === "string" && whole(clip.durationMs) && SHA256.test(String(clip.sha256)) && cue.startMs + clip.durationMs <= cue.endMs;
  };
  return cues.every(fits) && Object.keys(clips).every((id) => seen.has(id)) ? null : "bad-clips";
}
function parseTrack(input) {
  const refuse2 = (reason) => ({ ok: false, reason });
  if (input.length > MAX_SCRIPT_SIZE) return refuse2("too-large");
  const [header, ...blocks] = input.replace(/^﻿/, "").replace(/\r\n?/g, "\n").split(/\n(?:[ \t]*\n)+/).map((block) => block.split("\n"));
  if (!/^WEBVTT(?:[ \t]|$)/.test(header[0])) return refuse2("no-header");
  const headerLanguage = header.map((line) => /^Language:[ \t]*(\S+)[ \t]*$/i.exec(line)?.[1]).find((tag) => tag !== void 0 && HEADER_LANGUAGE.test(tag)) ?? null;
  let manifestText = null;
  let extended = false;
  const cues = [];
  for (const lines of blocks) {
    if (/^NOTE[ \t]+offscreen-track(?:[ \t]|$)/.test(lines[0])) {
      manifestText ??= lines.slice(1).join("\n");
      continue;
    }
    if (/^(?:NOTE|STYLE|REGION)(?:[ \t]|$)/.test(lines[0])) continue;
    const at = lines.findIndex((line) => line.includes("-->"));
    if (at === -1 || at > 1) continue;
    const timing = TIMING.exec(lines[at]);
    const startMs = toMs(timing?.[1]);
    const endMs = toMs(timing?.[2]);
    if (startMs === null || endMs === null) return refuse2("bad-timestamp");
    if (endMs <= startMs) return refuse2("end-before-start");
    const payload = lines.slice(at + 1).join(" ").trim();
    const words = plain(payload);
    if (!words) continue;
    const classes = CLASSED.exec(payload)?.[1].split(".") ?? [];
    extended ||= classes.includes("extended");
    cues.push({
      id: at === 1 ? lines[0].trim() : `cue-${cues.length + 1}`,
      startMs,
      endMs,
      text: words,
      tier: TIERS.find((tier) => classes.includes(tier)) ?? "standard"
    });
  }
  if (cues.length === 0) return refuse2("no-cues");
  cues.sort((a, b) => a.startMs - b.startMs);
  if (manifestText === null) {
    return {
      ok: true,
      manifest: null,
      headerLanguage,
      cues: cues.map((cue) => ({ ...cue, tier: "standard" }))
    };
  }
  let manifest;
  try {
    manifest = JSON.parse(manifestText);
  } catch {
    return refuse2("manifest-not-json");
  }
  if (extended) return refuse2("extended");
  const problem = manifestProblem(manifest) ?? cuesProblem(manifest, cues);
  if (problem) return refuse2(problem);
  return { ok: true, manifest, headerLanguage, cues };
}
var MAX_SCRIPT_SIZE, TIERS, KINDS, SCRIPT_BY, VOICE_BY, CREDIT_ROLES, TIMESTAMP, TIMING, HEADER_LANGUAGE, MANIFEST_LANGUAGE, SLUG, SHA256, CLASSED, ENTITIES, plain, isObject, filled, text2, whole, names;
var init_track = __esm({
  "src/overlays/track.ts"() {
    "use strict";
    init_types2();
    MAX_SCRIPT_SIZE = 1e6;
    TIERS = ["light", "standard"];
    KINDS = ["description-script", "narration-pack", "described-audio"];
    SCRIPT_BY = ["human", "ai-assisted", "ai", "unknown"];
    VOICE_BY = ["human", "synthetic", "on-device", "unknown"];
    CREDIT_ROLES = ["writers", "narrators", "qualityControl", "mix", "directors", "advisors"];
    TIMESTAMP = /^(?:(\d{2,}):)?([0-5]\d):([0-5]\d)\.(\d{3})$/;
    TIMING = /^(\S+)[ \t]+-->[ \t]+(\S+)/;
    HEADER_LANGUAGE = /^[a-z]{2,3}(?:-[a-z\d]{1,8})*$/i;
    MANIFEST_LANGUAGE = /^[a-z]{2,3}(?:-[A-Za-z\d]{1,8})*$/;
    SLUG = /^[a-z\d]+(?:-[a-z\d]+)*$/;
    SHA256 = /^[\da-f]{64}$/;
    CLASSED = /^<c\.([a-z.]+)>[\s\S]*<\/c>$/;
    ENTITIES = {
      amp: "&",
      lt: "<",
      gt: ">",
      quot: '"',
      apos: "'",
      nbsp: " ",
      lrm: "",
      rlm: ""
    };
    plain = (payload) => payload.replace(/<[^>]*>/g, "").replace(/&(\w+);/g, (entity, name) => ENTITIES[name] ?? entity).replace(/\s+/g, " ").trim();
    isObject = (v) => typeof v === "object" && v !== null && !Array.isArray(v);
    filled = (v) => isObject(v) && Object.keys(v).length > 0;
    text2 = (v) => typeof v === "string" && v !== "";
    whole = (v) => Number.isInteger(v);
    names = (v) => Array.isArray(v) && v.every(text2);
  }
});

var source_exports = {};
__export(source_exports, {
  MAX_LISTING_SIZE: () => MAX_LISTING_SIZE,
  fetchScript: () => fetchScript,
  findScripts: () => findScripts,
  getText: () => getText,
  isHttpsManifest: () => isHttpsManifest,
  isImdbId: () => isImdbId,
  listingUrl: () => listingUrl,
  openSource: () => openSource,
  parseJson: () => parseJson
});
function within(source, address, base = source) {
  try {
    const url = new URL(address, base);
    const folder = new URL(".", source).href;
    return url.protocol === "https:" && url.href.startsWith(folder) ? url.href : null;
  } catch {
    return null;
  }
}
async function getText(url, max, fetchFn) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);
  try {
    const response = await fetchFn(url, {
      credentials: "omit",
      redirect: "error",
      signal: controller.signal
    });
    if (response.url && new URL(response.url).href !== url) return refuse("redirected");
    if (response.status === 404) return { ok: true, value: null };
    if (!response.ok) return refuse("unreachable");
    if (Number(response.headers.get("content-length")) > max) {
      controller.abort();
      return refuse("too-large");
    }
    const body = await response.text();
    return body.length > max ? refuse("too-large") : { ok: true, value: body };
  } catch (error) {
    const { cause, message } = error;
    return refuse(/redirect/i.test(`${message} ${cause}`) ? "redirected" : "unreachable");
  } finally {
    clearTimeout(timer);
  }
}
function parseJson(body) {
  try {
    return JSON.parse(body);
  } catch {
    return null;
  }
}
function isHttpsManifest(address) {
  try {
    const url = new URL(address);
    return url.protocol === "https:" && !url.username && !url.password && !url.search && !url.hash && url.pathname.endsWith("/manifest.json");
  } catch {
    return false;
  }
}
async function openSource(address, fetchFn) {
  const typed = address.trim();
  if (!isHttpsManifest(typed)) return refuse("bad-address");
  const url = new URL(typed);
  const answer = await getText(url.href, MAX_LISTING_SIZE, fetchFn);
  if (!answer.ok) return answer;
  if (answer.value === null) return refuse("unreachable");
  const m = parseJson(answer.value);
  if (!isObject2(m) || m.schema !== 1 || !text3(m.id) || !SLUG2.test(m.id) || !text3(m.name) || !text3(m.contact)) {
    return refuse("broken");
  }
  const { id, name, contact } = m;
  return { ok: true, value: { address: url.href, manifest: { schema: 1, id, name, contact } } };
}
function listingUrl(source, { imdb, episode }) {
  if (!isImdbId(imdb)) throw new RangeError(`Not an IMDb title id: "${imdb}"`);
  const path = episode ? `${imdb}/${episode.season}/${episode.number}` : imdb;
  return new URL(`tracks/imdb/${path}.json`, source.address).href;
}
function readScript(source, listing, value) {
  if (!isObject2(value)) return null;
  const { id, revision, language, writer, durationMs, licence, url, alsoFits = [] } = value;
  if (!text3(id) || !SLUG2.test(id) || !positive(revision) || !positive(durationMs)) return null;
  if (!text3(language) || !LANGUAGE.test(language) || !WRITERS.includes(writer)) return null;
  if (!Array.isArray(alsoFits) || !alsoFits.every(positive)) return null;
  if (!text3(licence) || !text3(url, 2e3)) return null;
  const at = within(source.address, url, listing);
  if (!at) return null;
  return {
    id,
    revision,
    language,
    writer,
    durationMs,
    alsoFits,
    licence,
    url: at
  };
}
async function findScripts(source, query, fetchFn) {
  const listing = listingUrl(source, query);
  const answer = await getText(listing, MAX_LISTING_SIZE, fetchFn);
  if (!answer.ok) return answer;
  if (answer.value === null) return { ok: true, value: [] };
  const body = parseJson(answer.value);
  if (!isObject2(body) || body.schema !== 1 || !Array.isArray(body.tracks)) return refuse("broken");
  if (!body.tracks.every((track) => isObject2(track) && text3(track.kind))) return refuse("broken");
  const scripts = body.tracks.filter((track) => track.kind === "description-script").map((track) => readScript(source, listing, track));
  const known = scripts.filter((script) => script !== null);
  const ids = new Set(known.map((script) => script.id));
  if (known.length !== scripts.length || ids.size !== known.length) return refuse("broken");
  return { ok: true, value: known };
}
function matches(manifest, listed, query) {
  const { work } = manifest;
  const sameTitle = query.episode ? work.kind === "episode" && work.series?.season === query.episode.season && work.series.episode === query.episode.number : work.kind === "film" && work.ids?.imdb === query.imdb;
  return sameTitle && manifest.kind === "description-script" && manifest.id === listed.id && manifest.revision === listed.revision && manifest.language === listed.language && manifest.provenance.script === listed.writer && manifest.release.durationMs === listed.durationMs && listed.alsoFits.every((ms) => manifest.alsoFits?.some((o) => o.durationMs === ms)) && manifest.rights.licence === listed.licence;
}
async function fetchScript(listed, query, fetchFn) {
  const answer = await getText(listed.url, MAX_SCRIPT_SIZE, fetchFn);
  if (!answer.ok) return answer;
  if (answer.value === null) return refuse("unreachable");
  const parsed = parseTrack(answer.value);
  if (!parsed.ok) return refuse(parsed.reason);
  const { manifest } = parsed;
  if (!manifest || !matches(manifest, listed, query)) return refuse("mismatch");
  return { ok: true, value: { vtt: answer.value, manifest } };
}
var MAX_LISTING_SIZE, TIMEOUT_MS, SLUG2, LANGUAGE, IMDB, WRITERS, isObject2, text3, positive, refuse, isImdbId;
var init_source = __esm({
  "src/extensions/source.ts"() {
    "use strict";
    init_track();
    MAX_LISTING_SIZE = 1e5;
    TIMEOUT_MS = 1e4;
    SLUG2 = /^[a-z\d]+(?:-[a-z\d]+)*$/;
    LANGUAGE = /^[a-z]{2,3}(?:-[A-Za-z\d]{1,8})*$/;
    IMDB = /^tt\d{7,10}$/;
    WRITERS = ["human", "ai-assisted", "ai", "unknown"];
    isObject2 = (v) => typeof v === "object" && v !== null && !Array.isArray(v);
    text3 = (v, max = 200) => typeof v === "string" && v.trim() !== "" && v.length <= max;
    positive = (v) => Number.isSafeInteger(v) && v > 0;
    refuse = (reason) => ({ ok: false, reason });
    isImdbId = (imdb) => IMDB.test(imdb);
  }
});

import { readdirSync, readFileSync } from "node:fs";
import { registerHooks } from "node:module";
import { join, relative, sep } from "node:path";
registerHooks({
  resolve: (specifier, context, next) => next(
    context.parentURL?.endsWith(".ts") && specifier.startsWith(".") ? `${specifier}.ts` : specifier,
    context
  )
});
var { fetchScript: fetchScript2, findScripts: findScripts2, openSource: openSource2 } = await Promise.resolve().then(() => (init_source(), source_exports));
var ORIGIN = "https://source.invalid/";
var LISTING = /^(tt\d{7,10})(?:\/([1-9]\d*|0)\/([1-9]\d*|0))?$/;
var folderFetch = (folder) => async (url) => {
  const path = decodeURIComponent(new URL(url).pathname);
  try {
    return new Response(readFileSync(join(folder, path)));
  } catch (cause) {
    if (cause.code !== "ENOENT") throw cause;
    return new Response(null, { status: 404 });
  }
};
function folderTitles(folder) {
  const root = join(folder, "tracks", "imdb");
  return readdirSync(root, { recursive: true, withFileTypes: true }).filter((entry) => entry.isFile()).map((entry) => relative(root, join(entry.parentPath, entry.name))).map(
    (name) => name.split(sep).join("/").replace(/\.json$/, "")
  ).sort();
}
async function checkSource(address, titles, fetchFn) {
  const opened = await openSource2(address, fetchFn);
  if (!opened.ok) return { scripts: 0, problems: [`manifest.json: ${opened.reason}`] };
  const problems = [];
  let scripts = 0;
  for (const title of titles) {
    const [, imdb, season, number] = LISTING.exec(title) ?? [];
    if (!imdb) {
      problems.push(`${title}: not tt1234567 or tt1234567/season/episode`);
      continue;
    }
    const query = {
      imdb,
      ...season && { episode: { season: Number(season), number: Number(number) } }
    };
    const listed = await findScripts2(opened.value, query, fetchFn);
    if (!listed.ok) problems.push(`${title}: ${listed.reason}`);
    else if (listed.value.length === 0) problems.push(`${title}: lists no description script`);
    else
      for (const script of listed.value) {
        const got = await fetchScript2(script, query, fetchFn);
        if (got.ok) scripts += 1;
        else problems.push(`${title} ${script.id}: ${got.reason}`);
      }
  }
  if (titles.length === 0) problems.push("no title to check");
  return { scripts, problems };
}
var checkFolder = (folder) => checkSource(`${ORIGIN}manifest.json`, folderTitles(folder), folderFetch(folder));
if (process.argv[1] === new URL(import.meta.url).pathname) {
  const [target, ...titles] = process.argv.slice(2);
  if (!target) {
    console.error("usage: source-check.mjs <folder> | <https manifest address> <imdb id>...");
    process.exit(2);
  }
  const { scripts, problems } = target.startsWith("https://") ? await checkSource(target, titles, fetch) : await checkFolder(target);
  for (const problem of problems) console.error(problem);
  console.log(`${scripts} scripts read, ${problems.length} problems`);
  process.exit(problems.length ? 1 : 0);
}
export {
  checkFolder,
  checkSource
};
