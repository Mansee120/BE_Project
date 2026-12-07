# Frontend backup — "original"

- **What:** Exact copy of `frontend/` *before* the government-style redesign
  (indigo/rose theme, as it was in the working tree at backup time — including
  uncommitted changes, not just the last git commit).
- **Where:** `YojanaBench/original_frontend_backup/` (all 8 files: `index.html`,
  `grievance.html`, `voicetest.html`, `styles.css`, `app.js`, `grievance.js`,
  `voicebot.js`, `theme.js`).
- **To go back:** type **`original`** in the chat, or run manually from
  `YojanaBench/`:

  ```powershell
  powershell -ExecutionPolicy Bypass -File .\restore-original-frontend.ps1
  ```

  Then restart the server and hard-refresh (Ctrl+F5).
- The redesign only changes `styles.css` plus a small ribbon/footer markup in
  `index.html` / `grievance.html`. No JS logic or backend code were changed, so
  restoring is just copying these files back. (The backup also includes the
  `report-body` → `daily-report-body` duplicate-ID fix that landed in
  `app.js`/`index.html` right after the redesign started.)
