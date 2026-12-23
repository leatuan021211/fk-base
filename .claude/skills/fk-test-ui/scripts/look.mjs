#!/usr/bin/env node
// Open pages in Chromium at several widths and languages, save a screenshot of each, and report
// what a person would notice: console errors, failed requests, sideways scrolling.
//
// usage: node look.mjs URL|FILE.html ... [--out DIR] [--widths 360,768,1440] [--locales en,vi] [--dark]
//
// Run it where Playwright is installed (the frontend folder). Exit 0: nothing noticed, look at the
// screenshots; 1: problems listed; 2: wrong usage, or no Playwright or browser.
import { existsSync, mkdirSync } from "node:fs";
import { createRequire } from "node:module";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { parseArgs } from "node:util";

const USAGE = "usage: node look.mjs URL|FILE.html ... [--out DIR] [--widths 360,768,1440] [--locales en,vi] [--dark]";
const HEIGHT = 900;
const SETTLE_MS = 5000;

function stop(message) {
  console.error(message);
  process.exit(2);
}

function options() {
  try {
    return parseArgs({
      allowPositionals: true,
      options: {
        out: { type: "string", default: "look" },
        widths: { type: "string", default: "360,768,1440" },
        locales: { type: "string", default: "en,vi" },
        dark: { type: "boolean", default: false },
        help: { type: "boolean", default: false },
      },
    });
  } catch (error) {
    return stop(`${error.message}\n${USAGE}`);
  }
}

function toUrl(target) {
  if (/^https?:/.test(target)) return target;
  if (!existsSync(target)) stop(`${target}: no such file, and not an http(s) URL`);
  return pathToFileURL(resolve(target)).href;
}

async function launch() {
  const require = createRequire(join(process.cwd(), "look.mjs"));
  const found = ["playwright", "@playwright/test", "playwright-core"].flatMap((name) => {
    try {
      return [require(name).chromium];
    } catch {
      return [];
    }
  });
  if (!found.length) stop("Playwright is not installed here: run this in the frontend folder after npm install");
  const reasons = [];
  // Its own browser first, then the machine's Chrome, then the one of a Claude cloud session.
  for (const how of [{}, { channel: "chrome" }, { executablePath: "/opt/pw-browsers/chromium" }]) {
    try {
      return await found[0].launch(how);
    } catch (error) {
      reasons.push(error.message.split("\n")[0]);
    }
  }
  return stop(`no browser starts (npx playwright install chromium):\n  ${reasons.join("\n  ")}`);
}

async function look(browser, url, width, locale, { out, dark }) {
  const context = await browser.newContext({
    viewport: { width, height: HEIGHT },
    locale: locale === "vi" ? "vi-VN" : locale === "en" ? "en-US" : locale,
    colorScheme: dark ? "dark" : "light",
  });
  const page = await context.newPage();
  const problems = [];
  page.on("console", (message) => message.type() === "error" && problems.push(`console: ${message.text()}`));
  page.on("pageerror", (error) => problems.push(`exception: ${error.message}`));
  page.on("requestfailed", (request) => {
    const reason = request.failure()?.errorText ?? "";
    if (!reason.includes("ERR_ABORTED")) problems.push(`request: ${request.url()} ${reason}`);
  });
  try {
    const response = await page.goto(url, { waitUntil: "load" });
    if (response && response.status() >= 400) problems.push(`HTTP ${response.status()}`);
    await page.waitForLoadState("networkidle", { timeout: SETTLE_MS }).catch(() => {}); // a polling page never idles
    const sideways = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    if (sideways > 0) problems.push(`scrolls sideways by ${sideways} px`);
    const name = url.replace(/^\w+:\/+[^/]*\/?/, "").replace(/[^\w.-]+/g, "_").slice(-80) || "home";
    const file = join(out, `${name}-${width}-${locale}${dark ? "-dark" : ""}.png`);
    await page.screenshot({ path: file, fullPage: true });
    console.log(`${problems.length ? "LOOK" : "ok  "} ${width} ${locale} ${file}`);
  } catch (error) {
    problems.push(error.message.split("\n")[0]);
    console.log(`FAIL ${width} ${locale} ${url}`);
  }
  for (const problem of new Set(problems)) console.log(`     ${problem}`);
  await context.close();
  return problems.length;
}

const { values, positionals } = options();
if (values.help) {
  console.log(USAGE);
  process.exit(0);
}
if (!positionals.length) stop(USAGE);
const widths = values.widths.split(",").map(Number);
if (!widths.every((width) => width > 0)) stop(`--widths takes numbers, not ${values.widths}`);
const urls = positionals.map(toUrl);
const browser = await launch();
mkdirSync(values.out, { recursive: true });
const shots = urls.flatMap((url) => widths.flatMap((width) => values.locales.split(",").map((locale) => [url, width, locale])));
const counts = await Promise.all(shots.map((shot) => look(browser, ...shot, values)));
await browser.close();
process.exit(counts.some(Boolean) ? 1 : 0);
