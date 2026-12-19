"""Запись демонстрационного видео работы системы (Playwright, 1600x900, 16:9).

Запуск:  python record_demo.py  (backend :8000 и frontend :5173 должны быть запущены)
Результат: video/demo_nsi.mp4 (H.264, без звука) + video/poster.png.

Сценарий меняет демо-базу (создаёт задачу импорта и прогон качества),
поэтому перед записью сделайте резервную копию backend/db.sqlite3.
"""

import shutil
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
VIDEO_DIR = HERE / "video"
RAW_DIR = VIDEO_DIR / "raw"
CSV_PATH = VIDEO_DIR / "demo_materials.csv"
MP4_PATH = VIDEO_DIR / "demo_nsi.mp4"
UI = "http://127.0.0.1:5173"
API = "http://127.0.0.1:8000"

STEPS = [
    "Шаг 1 из 7 · Вход в систему и дашборд",
    "Шаг 2 из 7 · Справочники и список записей",
    "Шаг 3 из 7 · Карточка записи и история версий",
    "Шаг 4 из 7 · Проверка качества данных",
    "Шаг 5 из 7 · Импорт CSV в режиме dry-run",
    "Шаг 6 из 7 · REST API в Swagger UI",
    "Шаг 7 из 7 · Журнал аудита",
]

# Видимый курсор, волна от клика и нижняя плашка с номером шага:
# штатная запись Playwright курсор мыши не захватывает.
OVERLAY_JS = r"""
(() => {
  if (window.top !== window) return;
  const install = () => {
    if (document.getElementById('__demo_cursor')) return;
    const st = document.createElement('style');
    st.textContent = `
      #__demo_bar { position: fixed; left: 50%; bottom: 14px; transform: translateX(-50%);
        background: rgba(31,45,61,0.93); color: #fff; padding: 8px 18px; border-radius: 3px;
        font-family: Calibri, "Segoe UI", Arial, sans-serif; font-size: 15px; line-height: 1.2;
        font-weight: 500; letter-spacing: 0.2px; white-space: nowrap; z-index: 2147483647;
        pointer-events: none; box-shadow: 0 2px 8px rgba(0,0,0,0.25); }
      #__demo_cursor { position: fixed; left: 0; top: 0; width: 24px; height: 24px; z-index: 2147483647;
        pointer-events: none; will-change: transform; filter: drop-shadow(0 1px 2px rgba(0,0,0,0.45)); }
      .__demo_ripple { position: fixed; width: 34px; height: 34px; margin: -17px 0 0 -17px;
        border-radius: 50%; border: 2px solid rgba(46,117,182,0.95); background: rgba(46,117,182,0.22);
        z-index: 2147483646; pointer-events: none; animation: __demo_rip 420ms ease-out forwards; }
      @keyframes __demo_rip { 0% { transform: scale(0.35); opacity: 0.95; } 100% { transform: scale(1.5); opacity: 0; } }
    `;
    document.head.appendChild(st);
    const bar = document.createElement('div');
    bar.id = '__demo_bar';
    bar.textContent = 'Демонстрация работы системы';
    document.body.appendChild(bar);
    const cur = document.createElement('div');
    cur.id = '__demo_cursor';
    cur.innerHTML = '<svg width="24" height="24" viewBox="0 0 24 24"><path d="M2 2 L2 19.5 L6.7 15.2 L9.9 22 L12.6 20.8 L9.5 14.2 L15.8 14.2 Z" fill="#ffffff" stroke="#111111" stroke-width="1.4" stroke-linejoin="round"/></svg>';
    document.body.appendChild(cur);
    let cx = 0, cy = 0;
    const place = () => { cur.style.transform = `translate(${cx}px, ${cy}px)`; };
    window.__demoSet = (text) => { bar.textContent = text; };
    window.__demoPos = (x, y) => { cx = x; cy = y; place(); };
    window.addEventListener('mousemove', (e) => { cx = e.clientX; cy = e.clientY; place(); }, true);
    window.addEventListener('mousedown', (e) => {
      const r = document.createElement('div');
      r.className = '__demo_ripple';
      r.style.left = e.clientX + 'px';
      r.style.top = e.clientY + 'px';
      document.body.appendChild(r);
      setTimeout(() => r.remove(), 480);
    }, true);
    place();
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', install);
  else install();
})();
"""


class Recorder:
    def __init__(self, page):
        self.page = page
        self.t0 = time.monotonic()
        self.pos = (0.0, 0.0)

    def log(self, label):
        print(f"[{time.monotonic() - self.t0:6.1f}s] {label}", flush=True)

    def wait(self, ms):
        self.page.wait_for_timeout(ms)

    def goto(self, url):
        self.page.goto(url, wait_until="networkidle")
        # after a full page load the overlay is re-created: put the cursor where it was
        self.page.evaluate("(p) => window.__demoPos && window.__demoPos(p[0], p[1])", list(self.pos))

    def step(self, n):
        self.page.evaluate("(t) => window.__demoSet && window.__demoSet(t)", STEPS[n - 1])
        self.wait(250)
        self.log(STEPS[n - 1])

    def move(self, locator, fx=0.5, fy=0.5, steps=22, pause=150):
        locator.wait_for(state="visible", timeout=15000)
        locator.scroll_into_view_if_needed()
        box = locator.bounding_box()
        tx, ty = box["x"] + box["width"] * fx, box["y"] + box["height"] * fy
        self.page.mouse.move(tx, ty, steps=steps)
        self.pos = (tx, ty)
        self.wait(pause)
        return tx, ty

    def click(self, locator, fx=0.5, fy=0.5, steps=22, pause=160, settle=0):
        tx, ty = self.move(locator, fx, fy, steps, pause)
        self.page.mouse.down()
        self.wait(55)
        self.page.mouse.up()
        if settle:
            self.wait(settle)
        return tx, ty

    def menu(self, text):
        self.click(self.page.locator(".el-menu-item", has_text=text).first, pause=170, settle=150)
        self.page.wait_for_load_state("networkidle")
        self.wait(750)

    def pick_directory(self, text="materials"):
        self.click(self.page.locator(".page-header .el-select").first, pause=180, settle=520)
        opt = self.page.locator(".el-select-dropdown__item:visible", has_text=text).first
        self.click(opt, pause=220, settle=150)
        self.page.wait_for_load_state("networkidle")
        self.wait(800)

    def smooth_scroll(self, element, block="center", pause=700):
        element.evaluate("(el, block) => el.scrollIntoView({block, behavior: 'smooth'})", block)
        self.wait(pause)


def record():
    VIDEO_DIR.mkdir(parents=True, exist_ok=True)
    if RAW_DIR.exists():
        shutil.rmtree(RAW_DIR)
    RAW_DIR.mkdir(parents=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        ctx = browser.new_context(
            viewport={"width": 1600, "height": 900},
            device_scale_factor=1,
            locale="ru-RU",
            record_video_dir=str(RAW_DIR),
            record_video_size={"width": 1600, "height": 900},
        )
        ctx.add_init_script(OVERLAY_JS)
        page = ctx.new_page()
        r = Recorder(page)
        r.goto(f"{UI}/login")
        console_errors = []
        page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)

        # --- 1. Вход в систему и дашборд -------------------------------------
        r.step(1)
        r.wait(500)
        r.click(page.locator("input[type=password]"), fx=0.35, pause=200, settle=180)
        page.keyboard.type("admin123", delay=80)
        r.wait(350)
        r.click(page.locator("button:has-text('Войти')").first, pause=220)
        page.wait_for_url("**/dashboard", timeout=15000)
        page.wait_for_load_state("networkidle")
        r.wait(900)
        token = page.evaluate("localStorage.getItem('nsi_token')")
        r.move(page.locator(".stat-card").last, fx=0.5, fy=0.5, steps=18, pause=200)
        r.wait(3000)
        r.log("dashboard shown")

        # --- 2. Справочники и список записей «Материалы» ---------------------
        r.step(2)
        r.menu("Справочники")
        r.wait(700)
        mat_row = page.locator(".el-table__row", has_text="materials").first
        r.move(mat_row, fx=0.25, pause=250)
        r.wait(1000)
        r.click(mat_row.locator("button", has_text="Записи").first, pause=220)
        page.wait_for_load_state("networkidle")
        r.wait(900)
        al_row = page.locator(".el-table__row", has_text="AL-AD0").first
        r.move(page.locator(".page-title"), fx=0.3, pause=200)
        r.wait(1700)
        r.move(al_row, fx=0.35, pause=250)
        r.wait(700)
        r.click(al_row.locator("button", has_text="Открыть").first, pause=220)
        page.wait_for_load_state("networkidle")
        r.wait(800)
        r.log("opened record AL-AD0")

        # --- 3. Карточка записи и история версий -----------------------------
        r.step(3)
        r.move(page.locator(".el-descriptions").first, fx=0.5, fy=0.35, steps=20, pause=250)
        r.wait(1900)
        hist = page.locator(".el-timeline").first
        hist.wait_for(state="visible", timeout=8000)
        r.smooth_scroll(hist, block="center", pause=900)
        r.move(hist, fx=0.25, fy=0.3, steps=14, pause=250)
        r.wait(2200)
        r.log("record card + history shown")

        # --- 4. Проверка качества данных -------------------------------------
        r.step(4)
        r.menu("Качество данных")
        r.pick_directory("materials")
        r.move(page.locator(".el-tabs__nav").first, fx=0.12, pause=250)
        r.wait(1900)
        r.click(page.locator("button", has_text="Проверить").first, pause=230)
        page.wait_for_load_state("networkidle")
        r.wait(1100)
        issue_row = page.locator(".el-table__row", has_text="AL-AD0").first
        issue_row.wait_for(state="visible", timeout=8000)
        r.wait(600)
        r.move(issue_row, fx=0.35, pause=300)
        r.wait(3000)
        r.log("validation run + issue shown")

        # --- 5. Импорт CSV в режиме dry-run ----------------------------------
        r.step(5)
        r.menu("Импорт / экспорт")
        r.wait(400)
        r.pick_directory("materials")
        r.move(page.locator(".el-card__header", has_text="Задачи импорта").first, fx=0.4, pause=250)
        r.wait(1800)
        with page.expect_file_chooser() as fc:
            r.click(page.locator(".el-upload-dragger").first, fx=0.5, pause=230, settle=200)
        fc.value.set_files(str(CSV_PATH))
        r.wait(900)
        switch = page.locator(".el-switch").first
        r.move(switch, fx=0.35, pause=250)
        r.wait(900)
        r.click(page.locator("button", has_text="Импортировать").first, pause=230)
        page.wait_for_load_state("networkidle")
        r.wait(1000)
        first_job = page.locator(".el-card", has_text="Задачи импорта").first.locator(".el-table__row").first
        first_job.wait_for(state="visible", timeout=8000)
        r.move(first_job, fx=0.45, fy=0.5, pause=300)
        r.wait(3600)
        r.log("dry-run import done: " + " ".join(first_job.inner_text().split()))

        # --- 6. REST API в Swagger UI -----------------------------------------
        r.goto(f"{API}/api/docs/")
        r.wait(600)
        r.step(6)
        r.wait(1400)
        r.click(page.locator("button.authorize").first, pause=230, settle=650)
        auth_input = page.locator(".modal-ux input").nth(1)
        r.click(auth_input, fx=0.3, pause=200, settle=200)
        page.keyboard.type("Token " + token, delay=8)
        r.wait(400)
        r.click(page.locator(".modal-ux button", has_text="Authorize").nth(1), pause=230, settle=700)
        r.wait(800)
        r.click(page.locator(".modal-ux button", has_text="Close").last, pause=200, settle=650)

        op = page.locator(".opblock").filter(has_text="/api/records/").filter(has_text="GET").first
        op.wait_for(state="visible", timeout=10000)
        r.smooth_scroll(op, block="center", pause=800)
        r.click(op.locator(".opblock-summary").first, fx=0.35, pause=250, settle=750)
        r.click(op.locator("button.try-out__btn").first, pause=230, settle=650)
        r.click(op.locator("input[placeholder='directory']").first, fx=0.4, pause=200, settle=250)
        page.keyboard.type("1", delay=140)
        r.wait(500)
        r.click(op.locator("button.execute").first, pause=230, settle=1200)
        status = op.locator(".response-col_status").first
        status.wait_for(state="visible", timeout=10000)
        r.smooth_scroll(status, block="center", pause=800)
        r.move(status, fx=0.4, pause=300)
        r.wait(4600)
        r.log("swagger response: " + " ".join(status.inner_text().split()))

        # --- 7. Журнал аудита --------------------------------------------------
        r.goto(f"{UI}/audit")
        r.wait(600)
        r.step(7)
        r.wait(1600)
        r.click(page.locator(".toolbar .el-select").first, pause=230, settle=550)
        r.click(page.locator(".el-select-dropdown__item:visible", has_text="Изменение").first, pause=230, settle=200)
        page.wait_for_load_state("networkidle")
        r.wait(900)
        show = page.locator("button", has_text="Показать").first
        r.click(show, pause=250, settle=900)
        page.locator(".el-dialog").first.wait_for(state="visible", timeout=8000)
        r.move(page.locator(".el-dialog__title").first, fx=0.5, pause=300)
        r.wait(4300)
        page.evaluate("(t) => window.__demoSet && window.__demoSet(t)", "Демонстрация завершена")
        r.wait(1500)
        r.log("audit details shown; done")

        ctx.close()
        browser.close()

    raw = next(RAW_DIR.glob("*.webm"))
    print("raw video:", raw, raw.stat().st_size, "bytes", flush=True)
    if console_errors:
        print("console errors:", console_errors[:5], flush=True)

    import imageio_ffmpeg

    ff = imageio_ffmpeg.get_ffmpeg_exe()
    import subprocess

    subprocess.run(
        [ff, "-y", "-i", str(raw), "-vf", "fps=30", "-c:v", "libx264", "-preset", "medium",
         "-crf", "21", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(MP4_PATH)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    print("mp4:", MP4_PATH, MP4_PATH.stat().st_size, "bytes", flush=True)


if __name__ == "__main__":
    sys.exit(record())
