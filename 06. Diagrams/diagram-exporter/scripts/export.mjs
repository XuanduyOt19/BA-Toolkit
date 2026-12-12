// Batch PNG export. Draw.io Desktop handles .drawio; Chromium handles static HTML.
import { execFile } from "node:child_process";
import { constants } from "node:fs";
import { access, copyFile, mkdir, mkdtemp, readFile, rm } from "node:fs/promises";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { basename, extname, join, resolve } from "node:path";
import { parseArgs, promisify } from "node:util";

const { values, positionals } = parseArgs({
  allowPositionals: true,
  options: {
    out: { type: "string", default: "output/diagrams" },
    scale: { type: "string", default: "3" },
    drawio: { type: "string", default: process.env.DRAWIO_BIN || "drawio" },
    browser: { type: "string", default: process.env.CHROMIUM_BIN },
    page: { type: "string", default: "1" },
    help: { type: "boolean" },
  },
});

const usage = "node export.mjs [--out DIR] [--scale 3] [--page 1] [--drawio EXE] [--browser EXE] FILE ...";
const scale = Number(values.scale);
const pageNumber = Number(values.page);
let browser;

async function htmlToPng(source, target) {
  if (!browser) {
    const { chromium } = createRequire(import.meta.url)("playwright");
    browser = await chromium.launch({ executablePath: values.browser });
  }
  const page = await browser.newPage({
    javaScriptEnabled: false, serviceWorkers: "block", deviceScaleFactor: scale,
    viewport: { width: 1440, height: 960 },
  });
  try {
    const blocked = [];
    await page.route("**/*", route => {
      blocked.push(route.request().resourceType());
      return route.abort();
    });
    await page.setContent(await readFile(source, "utf8"), { waitUntil: "load" });
    await page.evaluate(() => document.fonts.ready.then(() => true));
    if (blocked.length || await page.locator("img").evaluateAll(images => images.some(i => !i.naturalWidth))) {
      throw new Error("HTML chứa tài nguyên ngoài hoặc ảnh lỗi. Hãy nhúng tài nguyên vào tệp.");
    }
    const diagram = page.locator("[data-diagram]");
    if (await diagram.count()) {
      await diagram.screenshot({ path: target, scale: "device", animations: "disabled" });
    } else {
      await page.screenshot({ path: target, fullPage: true, scale: "device", animations: "disabled" });
    }
  } finally {
    await page.close();
  }
}

async function exportOne(source, destination, temp) {
  const png = join(temp, "render.png");
  if (extname(source).toLowerCase() === ".drawio") {
    await promisify(execFile)(values.drawio, [
      "--export", "--format", "png", "--scale", String(scale), "--border", "12",
      ...(pageNumber === 1 ? [] : ["--page-index", String(pageNumber)]), "--output", png, source,
    ], { windowsHide: true, timeout: 60000 });
  } else {
    await htmlToPng(source, png);
  }
  const bytes = await readFile(png);
  if (!bytes.subarray(0, 8).equals(Buffer.from("89504e470d0a1a0a", "hex")) ||
      bytes.length < 32 || bytes.readUInt32BE(16) < 2 || bytes.readUInt32BE(20) < 2) {
    throw new Error("Không có ảnh PNG hợp lệ");
  }
  await copyFile(png, destination, constants.COPYFILE_EXCL);
  console.log(`${destination} (${bytes.readUInt32BE(16)} × ${bytes.readUInt32BE(20)})`);
}

async function main() {
  if (values.help) return console.log(usage);
  if (!positionals.length || !Number.isInteger(scale) || scale < 1 || scale > 6 ||
      !Number.isInteger(pageNumber) || pageNumber < 1) throw new Error(usage);
  const jobs = new Map();
  for (const file of positionals) {
    const ext = extname(file);
    if (![".drawio", ".html", ".htm"].includes(ext.toLowerCase())) throw new Error("Chỉ nhận Draw.io hoặc HTML");
    await access(file);
    const out = resolve(values.out, basename(file, ext) + ".png");
    const key = process.platform === "win32" ? out.toLowerCase() : out;
    if (jobs.has(key)) throw new Error("Hai đầu vào trùng tên ảnh: " + out);
    jobs.set(key, [resolve(file), out]);
  }
  await mkdir(values.out, { recursive: true });
  for (const [src, dest] of jobs.values()) {
    const dir = await mkdtemp(join(tmpdir(), "ba-diagram-"));
    try {
      await exportOne(src, dest, dir);
    } catch (error) {
      process.exitCode = 1;
      console.error(src + ": " + error.message);
    } finally {
      await rm(dir, { recursive: true, force: true });
    }
  }
}

try {
  await main();
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
} finally {
  await browser?.close();
}
