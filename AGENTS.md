# Agent Notes

- Start by reading `README.md`, `handoff.md`, and the latest file in `notes/`.
- This repo is only the investigation workspace. Treat the game install, ME3Tweaks-managed folders, and downloaded mod archives as read-only evidence unless the user explicitly approves a specific change.
- The downloaded PTO archive is not the installed mod state. Inspect ME3Tweaks-managed installed data and the game install for active state.
- For Mass Effect / MELE / ME3Tweaks / Legendary Explorer tasks, read `agent-guides/mass-effect-modding/README.md` after the normal startup pass; treat `docs/` as the source of truth.
- Before proposing any destructive or game-mutating action, record the action, why it may help, and what files/state it would affect.
- Keep committed evidence small and sanitized. Do not add archives, extracted assets, raw private logs, or generated backups.
- For file-modifying sessions, commit relevant changes before ending and at coherent milestones.
  - Before committing, inspect `git status --short`.; stage only current-task files, never unrelated or pre-existing changes unless instructed by user to.
  - If no commit is safe, say why and report remaining dirty files.