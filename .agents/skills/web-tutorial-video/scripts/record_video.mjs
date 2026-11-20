#!/usr/bin/env node
/**
 * Bước 3 (Audio-Driven Pipeline): Quay video thao tác bằng Playwright theo đúng nhịp Audio.
 * Hỗ trợ 2 chế độ:
 *   --mode debug  : Chạy mở trình duyệt (headed: true), không bắt buộc render FFmpeg để kiểm tra nhanh selector.
 *   --mode render : Chạy headless chuẩn nét (viewport 1280x720, deviceScaleFactor 2, recordVideo 1920x1080),
 *                   ghi lại raw.webm và timeline.json thực tế từng millisecond.
 */

import fs from "node:fs";
import path from "node:path";
import { chromium } from "playwright";
import {
  injectVisualOverlay,
  ensureOverlayMounted,
  highlightAndMoveTo,
  triggerClickRipple,
  clearHighlight,
} from "./visual_overlay.mjs";

function parseArgs(argv) {
  const args = { manifest: "build/manifest.json", mode: "render", storageState: "" };
  for (let i = 2; i < argv.length; i++) {
    const k = argv[i];
    if (k === "--manifest" && argv[i + 1]) args.manifest = argv[++i];
    else if (k === "--mode" && argv[i + 1]) args.mode = argv[++i];
    else if (k === "--storage-state" && argv[i + 1]) args.storageState = argv[++i];
  }
  return args;
}

/**
 * Giải quyết biến môi trường dạng ${ENV_VAR} trong value để không hardcode tài khoản/mật khẩu thật.
 */
function resolveEnvPlaceholders(str) {
  if (typeof str !== "string") return str;
  return str.replace(/\$\{([A-Z0-9_]+)\}/gi, (_, name) => process.env[name] || "");
}

async function executeStepAction(page, action, typingDelay = 70) {
  if (!action || typeof action !== "object") return;
  const type = (action.type || "wait").toLowerCase();

  if (type === "navigate" || type === "goto") {
    await page.goto(action.url, { waitUntil: action.waitUntil || "networkidle" });
    await ensureOverlayMounted(page);
    return;
  }

  if (type === "wait") {
    await page.waitForTimeout(Number(action.ms || 1000));
    return;
  }

  if (type === "scroll") {
    const dy = Number(action.deltaY ?? 450);
    await page.mouse.wheel(0, dy);
    await page.waitForTimeout(350);
    return;
  }

  const selector = action.selector;
  if (!selector) throw new Error("Bước " + type + " cần selector của phần tử trên màn hình.");

  const locator = page.locator(selector).first();
  await locator.waitFor({ state: "visible", timeout: action.timeout || 15000 });
  const pos = await highlightAndMoveTo(page, locator, 300);

  if (type === "click") {
    if (pos) await triggerClickRipple(page, pos.x, pos.y);
    await locator.click();
  } else if (type === "fill" || type === "type") {
    if (pos) await triggerClickRipple(page, pos.x, pos.y);
    await locator.click();
    if (action.clear !== false) {
      await locator.fill("");
    }
    const textVal = resolveEnvPlaceholders(String(action.value ?? ""));
    await locator.pressSequentially(textVal, { delay: typingDelay });
    await clearHighlight(page);
  } else if (type === "select") {
    await locator.selectOption(action.value);
    await clearHighlight(page);
  } else if (type === "press") {
    await locator.press(action.key || "Enter");
    await clearHighlight(page);
  } else if (type === "hover") {
    await locator.hover();
  }
}

async function main() {
  const args = parseArgs(process.argv);
  const isDebug = args.mode === "debug" || args.mode === "preview";

  const manifestPath = path.resolve(args.manifest);
  if (!fs.existsSync(manifestPath)) {
    console.error(`Không tìm thấy file manifest: ${manifestPath}`);
    process.exit(1);
  }

  const rawText = fs.readFileSync(manifestPath, "utf8").replace(/^\uFEFF/, "");
  const manifest = JSON.parse(rawText);
  const firstAction = manifest.steps?.[0]?.action;
  if (!manifest.base_url && !["navigate", "goto"].includes(firstAction?.type)) {
    throw new Error("Điền base_url hoặc mở màn hình bằng bước navigate đầu tiên.");
  }
  const buildDir = path.resolve(manifest.build_dir || path.dirname(manifestPath));
  const videoTmpDir = path.join(buildDir, "_video_tmp");
  fs.mkdirSync(videoTmpDir, { recursive: true });

  const browserCfg = manifest.browser || {};
  const viewport = browserCfg.viewport || { width: 1280, height: 720 };
  const recordSize = browserCfg.recordSize || { width: 1920, height: 1080 };
  const storageStatePath = args.storageState || browserCfg.storageState || process.env.STORAGE_STATE || "";

  console.log("=".repeat(65));
  console.log(` BƯỚC 3 (PLAYWRIGHT RECORD): Chế độ = ${isDebug ? "DEBUG (Headed)" : "RENDER (Headless 1080p)"}`);
  console.log("=".repeat(65));

  const browser = await chromium.launch({
    headless: !isDebug,
    slowMo: isDebug ? 80 : 0,
  });

  const contextOpts = {
    viewport,
    deviceScaleFactor: 2,
    ...(isDebug ? {} : { recordVideo: { dir: videoTmpDir, size: recordSize } }),
  };

  if (storageStatePath && fs.existsSync(storageStatePath)) {
    contextOpts.storageState = storageStatePath;
    console.log(` -> Đã nạp phiên đăng nhập sẵn (storageState): ${storageStatePath}`);
  }

  const context = await browser.newContext(contextOpts);
  const videoStartTime = Date.now();
  const page = await context.newPage();

  await injectVisualOverlay(page);

  if (manifest.base_url) {
    console.log(` -> Mở trang khởi đầu: ${manifest.base_url}`);
    await page.goto(manifest.base_url, { waitUntil: "networkidle" });
    await ensureOverlayMounted(page);
  }

  if (browserCfg.initialSelector) {
    await page.locator(browserCfg.initialSelector).first().waitFor({ state: "visible", timeout: 15000 });
  }
  await page.waitForTimeout(400);

  const timelineSteps = [];
  for (const step of manifest.steps || []) {
    const stepStartAbs = Date.now();
    const actualStartMs = stepStartAbs - videoStartTime;
    const audioDurMs = Number(step.audio_duration_ms || 2000);
    const padMs = Number(step.post_pad_ms ?? 400);

    console.log(` -> [${step.id}] Bắt đầu tại ${actualStartMs}ms (Audio: ${audioDurMs}ms) - ${step.subtitle_text}`);
    await executeStepAction(page, step.action, Number(browserCfg.typingDelay || 70));

    const elapsedMs = Date.now() - stepStartAbs;
    const requiredMs = audioDurMs + padMs;
    if (elapsedMs < requiredMs) {
      const waitRemainder = requiredMs - elapsedMs;
      await page.waitForTimeout(waitRemainder);
    }

    const actualEndMs = Date.now() - videoStartTime;
    timelineSteps.push({
      id: step.id,
      index: step.index,
      subtitle_text: step.subtitle_text,
      tts_text: step.tts_text,
      audio_file: step.audio_file,
      audio_duration_ms: audioDurMs,
      actual_start_ms: actualStartMs,
      actual_end_ms: actualEndMs,
    });
  }

  await page.waitForTimeout(500);
  const videoObj = page.video();
  await context.close();
  await browser.close();

  let rawWebmPath = "";
  if (videoObj) {
    const recordedFile = await videoObj.path();
    rawWebmPath = path.join(buildDir, "raw.webm");
    fs.copyFileSync(recordedFile, rawWebmPath);
    fs.rmSync(videoTmpDir, { recursive: true, force: true });
    console.log(` -> [THÀNH CÔNG] Đã lưu video thô: ${rawWebmPath}`);
  }

  const timelineData = {
    mode: isDebug ? "debug" : "render",
    raw_video: rawWebmPath,
    total_recorded_ms: Date.now() - videoStartTime,
    steps: timelineSteps,
  };

  const timelinePath = path.join(buildDir, "timeline.json");
  fs.writeFileSync(timelinePath, JSON.stringify(timelineData, null, 2), "utf8");
  console.log(` -> [THÀNH CÔNG] Đã lưu timeline thực tế: ${timelinePath}`);
}

main().catch((err) => {
  console.error("[LỖI PLAYWRIGHT]:", err);
  process.exit(1);
});

