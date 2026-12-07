import { spawn } from "node:child_process";
import { mkdtemp, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import process from "node:process";
import { chromium } from "playwright";

const repoRoot = new URL("..", import.meta.url).pathname;
const token = "e2etoken";
let server = null;
let browser = null;

function log(message) {
  process.stdout.write(`[e2e] ${message}\n`);
}

function waitForUrl(child) {
  return new Promise((resolve, reject) => {
    let buffer = "";
    const timer = setTimeout(() => reject(new Error("timed out waiting for web server URL")), 20000);
    child.stdout.on("data", (chunk) => {
      buffer += chunk.toString();
      const match = buffer.match(/http:\/\/127\.0\.0\.1:\d+\/\?token=[A-Za-z0-9_-]+/);
      if (match) {
        clearTimeout(timer);
        resolve(match[0]);
      }
    });
    child.stderr.on("data", (chunk) => {
      process.stderr.write(chunk);
    });
    child.on("exit", (code) => {
      clearTimeout(timer);
      reject(new Error(`web server exited early with code ${code}`));
    });
  });
}

async function main() {
  const home = await mkdtemp(join(tmpdir(), "wifiatk-e2e-"));
  server = spawn(
    "python3",
    ["-m", "wifiatk", "web", "--demo", "--port", "0", "--token", token, "--no-browser", "--no-color"],
    {
      cwd: repoRoot,
      env: {
        ...process.env,
        WIFIATK_HOME: home,
        WIFIATK_DEMO_SPEED: "0.02",
        WIFIATK_NONINTERACTIVE: "1",
      },
      stdio: ["ignore", "pipe", "pipe"],
    }
  );

  const url = await waitForUrl(server);
  log(`server: ${url}`);

  browser = await chromium.launch({ headless: true });
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
  await page.goto(url, { waitUntil: "domcontentloaded" });

  if (!(await page.title()).includes("WifiATK")) {
    throw new Error("unexpected page title");
  }
  await page.waitForFunction(
    () => {
      const node = document.querySelector("#status-text");
      return node && node.textContent.trim() !== "...";
    },
    null,
    { timeout: 10000 }
  );
  const status = (await page.textContent("#status-text")).trim();
  if (!status.toLowerCase().includes("demo")) {
    throw new Error(`expected DEMO status, got ${status}`);
  }
  log("status pill is DEMO");

  await page.click("#scan-btn");
  await page.waitForFunction(() => document.querySelectorAll("#scan-body tr").length >= 4, null, {
    timeout: 10000,
  });
  const rows = await page.$$eval("#scan-body tr", (nodes) => nodes.length);
  if (rows < 4) throw new Error("scan table did not fill");
  log(`scan rows: ${rows}`);

  await page.click("#scan-body tr:first-child button");
  await page.waitForSelector("#target-details:not([hidden])");
  const target = (await page.textContent("#target-ssid")).trim();
  if (target !== "Koti_5G") throw new Error(`unexpected target: ${target}`);
  log(`target: ${target}`);

  await page.screenshot({ path: join(repoRoot, "screenshots", "wifiatk-dashboard.png"), fullPage: true });

  await page.fill("#confirm-input", "OWN");
  await page.click("#run-btn");
  await page.waitForFunction(
    () => {
      const badge = document.querySelector("#job-state");
      return badge && ["done", "error"].includes(badge.textContent.trim());
    },
    null,
    { timeout: 15000 }
  );
  const jobState = (await page.textContent("#job-state")).trim();
  const consoleText = await page.textContent("#console");
  if (jobState !== "done") throw new Error(`job ended in state ${jobState}`);
  if (!consoleText.includes("CRACKED")) throw new Error("demo output did not include CRACKED");
  log("demo attack finished with CRACKED output");

  await page.screenshot({ path: join(repoRoot, "screenshots", "wifiatk-attack.png"), fullPage: true });

  await page.click("#lang-toggle");
  await page.waitForFunction(() => document.documentElement.lang === "fi", null, { timeout: 5000 });
  const fiScan = (await page.textContent("#scan-title")).trim();
  if (!fiScan.toLowerCase().includes("lähellä")) throw new Error(`Finnish UI not applied: ${fiScan}`);
  log("Finnish UI applied");

  await page.click("#help-open");
  await page.waitForSelector("#help-dialog[open]");
  const helpText = await page.textContent("#help-body");
  if (!helpText || helpText.length < 40) throw new Error("help content did not load");
  await page.click("#help-close");
  await page.screenshot({ path: join(repoRoot, "screenshots", "wifiatk-finnish.png"), fullPage: true });
  log("help dialog loaded");

  await browser.close();
  browser = null;
  server.kill("SIGTERM");
  server = null;
  await rm(home, { recursive: true, force: true });
  log("E2E OK");
}

main().catch(async (error) => {
  console.error("[e2e] FAILED:", error.message);
  if (browser) await browser.close().catch(() => {});
  if (server) server.kill("SIGKILL");
  process.exitCode = 1;
});
