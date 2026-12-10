"""Check kinoafisha.ge for sessions on a target date and push an ntfy alert.

Config (environment variables):
  MOVIES        comma-separated movie slugs, e.g. "dune-part-three,avengers-doomsday"
  TARGET_DATE   DD-MM-YYYY, e.g. "23-12-2026"
  NTFY_TOPIC    ntfy.sh topic everyone subscribes to (if missing, the message is only printed)
  STATE_FILE    where already-alerted movies are remembered (default: state.json)
"""
import json
import os
import re
import sys
import urllib.parse
import urllib.request

BASE = "https://kinoafisha.ge"
UA = "Mozilla/5.0 (ticket-watch bot)"


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", errors="replace")


def booking_links(html: str):
    """Return (cinema_code, date, time) for every booking link on the page."""
    out = set()
    for raw in re.findall(r'href="/booking/([^"]+)"', html):
        parts = urllib.parse.unquote(raw).split("/")  # e.g. ami_5/17-12-2026/15:00
        if len(parts) >= 3:
            out.add((parts[0], parts[1], parts[2]))
    return out


def sessions_on(slug: str, date: str):
    html = fetch(f"{BASE}/movie/{slug}?date={date}")
    links = booking_links(html)
    if not links:
        print(f"  warning: no booking links at all on {slug} page (layout changed?)")
    return sorted(l for l in links if l[1] == date)


def send_ntfy(title: str, text: str, link: str) -> None:
    topic = os.environ.get("NTFY_TOPIC")
    if not topic:
        print(f"  (no NTFY_TOPIC, would send:)\n{title}\n{text}\n{link}")
        return
    req = urllib.request.Request(
        f"https://ntfy.sh/{topic}",
        data=text.encode("utf-8"),
        headers={
            "Title": title,          # headers must be plain ASCII
            "Priority": "urgent",    # loud, bypasses quiet notification style
            "Tags": "ticket,rotating_light",
            "Click": link,           # tapping the notification opens the page
            "Actions": f"view, Open page, {link}",
        },
    )
    urllib.request.urlopen(req, timeout=30).read()


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    movies = [m.strip() for m in os.environ.get("MOVIES", "").split(",") if m.strip()]
    date = os.environ.get("TARGET_DATE", "").strip()
    if not movies or not re.fullmatch(r"\d\d-\d\d-\d{4}", date):
        print("Set MOVIES and TARGET_DATE (DD-MM-YYYY).")
        return 2

    state_file = os.environ.get("STATE_FILE", "state.json")
    try:
        with open(state_file, encoding="utf-8") as f:
            state = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        state = {}
    alerted = set(state.get(date, []))

    errors = 0
    for slug in movies:
        if slug in alerted:
            print(f"{slug}: already alerted for {date}, skipping")
            continue
        try:
            found = sessions_on(slug, date)
        except Exception as e:  # network hiccup: try again next run
            print(f"{slug}: fetch failed: {e}")
            errors += 1
            continue
        print(f"{slug}: {len(found)} sessions on {date}")
        if not found:
            continue
        cinemas = sorted({c.split("_")[0] for c, _, _ in found})
        times = ", ".join(sorted({t for _, _, t in found}))
        name = slug.replace("-", " ").title()
        send_ntfy(
            title=f"{name}: tickets for {date} are open!",
            text=f"{len(found)} sessions in {len(cinemas)} cinemas\nTimes: {times}",
            link=f"{BASE}/movie/{slug}?date={date}",
        )
        alerted.add(slug)

    state[date] = sorted(alerted)
    with open(state_file, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
    return 1 if errors == len(movies) else 0


if __name__ == "__main__":
    sys.exit(main())
