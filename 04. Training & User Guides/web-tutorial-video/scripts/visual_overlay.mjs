/**
 * Reusable Visual Overlay Helper Module cho Playwright:
 * - Con trỏ giả lập mượt (smooth cubic-bezier easing).
 * - Hiệu ứng sóng lan tỏa (ripple) khi click.
 * - Khung viền sáng (focus ring highlight) quanh phần tử mục tiêu trước khi tương tác 300ms.
 */

export async function injectVisualOverlay(page) {
  await page.addInitScript(() => {
    const mountOverlay = () => {
      if (document.getElementById("__agy_cursor__")) return;

      const style = document.createElement("style");
      style.id = "__agy_overlay_style__";
      style.textContent = `
        #__agy_cursor__ {
          position: fixed;
          top: 0;
          left: 0;
          width: 22px;
          height: 22px;
          margin-left: -11px;
          margin-top: -11px;
          border-radius: 50%;
          background: rgba(239, 68, 68, 0.88);
          border: 2.5px solid #ffffff;
          box-shadow: 0 2px 10px rgba(0, 0, 0, 0.35);
          pointer-events: none;
          z-index: 2147483647;
          transition: transform 0.38s cubic-bezier(0.22, 1, 0.36, 1), background-color 0.15s ease;
          transform: translate3d(640px, 360px, 0);
        }
        .__agy_ripple__ {
          position: fixed;
          width: 36px;
          height: 36px;
          margin-left: -18px;
          margin-top: -18px;
          border-radius: 50%;
          border: 3px solid rgba(245, 158, 11, 0.95);
          background: rgba(251, 191, 36, 0.25);
          pointer-events: none;
          z-index: 2147483646;
          animation: __agy_ripple_anim__ 0.52s ease-out forwards;
        }
        @keyframes __agy_ripple_anim__ {
          0% { transform: scale(0.35); opacity: 1; }
          100% { transform: scale(2.1); opacity: 0; }
        }
        #__agy_focus_ring__ {
          position: fixed;
          pointer-events: none;
          z-index: 2147483645;
          border: 3px solid #f59e0b;
          border-radius: 8px;
          box-shadow: 0 0 0 4px rgba(245, 158, 11, 0.28);
          transition: all 0.22s cubic-bezier(0.22, 1, 0.36, 1);
          opacity: 0;
        }
      `;
      document.head.appendChild(style);

      const ring = document.createElement("div");
      ring.id = "__agy_focus_ring__";
      document.body.appendChild(ring);

      const cursor = document.createElement("div");
      cursor.id = "__agy_cursor__";
      document.body.appendChild(cursor);
    };

    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", mountOverlay);
    } else {
      mountOverlay();
    }
  });
}

export async function ensureOverlayMounted(page) {
  await page.evaluate(() => {
    if (!document.getElementById("__agy_cursor__")) {
      const ev = new Event("DOMContentLoaded");
      document.dispatchEvent(ev);
    }
  });
}

/**
 * Làm nổi bật phần tử mục tiêu 300ms và di chuyển con trỏ mượt đến tâm phần tử.
 */
export async function highlightAndMoveTo(page, locator, highlightDurationMs = 300) {
  await locator.scrollIntoViewIfNeeded().catch(() => {});
  const box = await locator.boundingBox();
  if (!box) return null;

  const targetX = Math.round(box.x + box.width / 2);
  const targetY = Math.round(box.y + box.height / 2);

  await page.evaluate(
    ({ x, y, bx, by, bw, bh }) => {
      const ring = document.getElementById("__agy_focus_ring__");
      if (ring) {
        ring.style.left = `${bx - 4}px`;
        ring.style.top = `${by - 4}px`;
        ring.style.width = `${bw + 8}px`;
        ring.style.height = `${bh + 8}px`;
        ring.style.opacity = "1";
      }
      const cursor = document.getElementById("__agy_cursor__");
      if (cursor) {
        cursor.style.transform = `translate3d(${x}px, ${y}px, 0)`;
      }
    },
    { x: targetX, y: targetY, bx: box.x, by: box.y, bw: box.width, bh: box.height }
  );

  await page.mouse.move(targetX, targetY, { steps: 14 });
  if (highlightDurationMs > 0) {
    await page.waitForTimeout(highlightDurationMs);
  }
  return { x: targetX, y: targetY, box };
}

/**
 * Tạo hiệu ứng vòng tròn lan tỏa (ripple) tại vị trí click và ẩn khung highlight.
 */
export async function triggerClickRipple(page, x, y) {
  await page.evaluate(
    ({ cx, cy }) => {
      const ripple = document.createElement("div");
      ripple.className = "__agy_ripple__";
      ripple.style.left = `${cx}px`;
      ripple.style.top = `${cy}px`;
      document.body.appendChild(ripple);
      setTimeout(() => ripple.remove(), 550);

      const ring = document.getElementById("__agy_focus_ring__");
      if (ring) ring.style.opacity = "0";
    },
    { cx: x, cy: y }
  );
}

export async function clearHighlight(page) {
  await page.evaluate(() => {
    const ring = document.getElementById("__agy_focus_ring__");
    if (ring) ring.style.opacity = "0";
  }).catch(() => {});
}

