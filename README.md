# Ticket bot

Every 2 minutes, GitHub Actions checks the kinoafisha.ge movie pages. When sessions for
`TARGET_DATE` appear, it sends one loud push notification through [ntfy](https://ntfy.sh).

## Setup

### 1. Phones (everyone in the group)
1. Install **ntfy**: [Android](https://play.google.com/store/apps/details?id=io.heckel.ntfy) / [iPhone](https://apps.apple.com/app/ntfy/id1625396347).
2. Tap **+** and subscribe to the topic: (the topic name you were given, kept private)
   Leave the server as the default, ntfy.sh.
3. Allow notifications. On Android, let urgent notifications break through Do Not Disturb if you want.

Treat the topic name like a password. Anyone who knows it can read or send to it.

### 2. GitHub
1. Create a new **public** repository (public repos get unlimited free Actions minutes; the topic stays in a secret).
2. Upload this folder's contents, including `.github/workflows/check.yml`.
3. Open **Settings → Secrets and variables → Actions → New repository secret** and add:
   `NTFY_TOPIC` = your topic name
4. Open the **Actions** tab. If asked, enable workflows. Then open **Ticket check → Run workflow** to test it.

### Test the alert
Temporarily set `TARGET_DATE` in the workflow to a date already on sale, such as `22-12-2026`, and run it.
Everyone should get a notification. Then delete `state.json` from the repository and set the date back to `23-12-2026`.

## Changing movies / date
Edit `MOVIES` (the slugs from the URL, comma-separated) and `TARGET_DATE` in the workflow file.

## Notes
- Each movie alerts once per date. `state.json` remembers what has been sent. Delete it to reset.
- Each run checks every 2 minutes for ~5h40m and then starts the next run itself. An hourly schedule restarts the chain if it ever breaks.
- To stop: Actions → Ticket check → ⋯ → Disable workflow, then cancel the running run.
