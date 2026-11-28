#!/usr/bin/env python3
"""Keep a local transcript archive of Mike McCulloch's YouTube channel up to date.

Each run:
  1. lists the channel's videos with yt-dlp and fetches auto-captions + metadata
     only for videos not yet in videos.json (raw files go to downloads/, git-ignored);
  2. converts every raw .vtt into a clean, timestamped transcripts/<date>-<id>-<slug>.txt
     (local only: transcripts/ is git-ignored via _tools/licenses.json);
  3. updates videos.json (public metadata) and regenerates the video table in the
     channel README between the VIDEO-INDEX markers.

Usage (from the repository root):
  python3 -I _tools/youtube_transcripts.py                 # fetch new videos, rebuild
  python3 -I _tools/youtube_transcripts.py --no-fetch      # rebuild from raw files only
  python3 -I _tools/youtube_transcripts.py --import DIR    # copy existing .vtt/.info.json from DIR first
  python3 -I _tools/youtube_transcripts.py --cookies-from-browser chrome   # if YouTube blocks scripts

Requires yt-dlp on PATH for fetching (brew install yt-dlp). Otherwise stdlib only.
Downloaded files are treated as untrusted data: they are parsed as JSON/text, never executed.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "07-media" / "2017-mcculloch-youtube-channel"
TRANSCRIPTS = FOLDER / "transcripts"
VIDEOS_JSON = FOLDER / "videos.json"
README = FOLDER / "README.md"
RAW = ROOT / "downloads" / "youtube-mcculloch"
CHANNEL = "https://www.youtube.com/@mikemcculloch4505/videos"
BEGIN, END = "<!-- BEGIN VIDEO-INDEX -->", "<!-- END VIDEO-INDEX -->"
ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")

# Keyword -> evidence note, used only to suggest a "related" column. Matched on title + description.
EVIDENCE = {
    "pioneer": "pioneer-anomaly", "flyby": "flyby-anomaly", "fly-by": "flyby-anomaly",
    "galax": "galaxy-rotation", "dark matter": "galaxy-rotation", "lensing": "galaxy-rotation",
    "wide binar": "wide-binaries", "proxima": "wide-binaries", "globular": "globular-clusters",
    "dwarf": "dwarf-galaxies", "cosmic acceleration": "cosmic-acceleration", "dark energy": "cosmic-acceleration",
    "cosmolog": "cosmology", "big bang": "cosmology", "emdrive": "emdrive", "em drive": "emdrive",
    "thrust": "propulsion", "propell": "propulsion", "drive": "propulsion", "ivo": "propulsion",
    "capacitor": "propulsion", "interstellar": "propulsion", "lab test": "lab-tests",
    "derivation": "derivation", "uncertainty principle": "derivation", "criticism": "derivation",
}


# ---------- fetching ----------

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def channel_ids(cookies):
    cmd = ["yt-dlp", "--flat-playlist", "--print", "id", *cookies, CHANNEL]
    r = run(cmd)
    if r.returncode != 0:
        sys.exit(f"yt-dlp failed listing the channel:\n{r.stderr[-2000:]}")
    return [i for i in r.stdout.split() if ID_RE.match(i)]


def fetch(ids, cookies):
    RAW.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        f.write("\n".join(f"https://www.youtube.com/watch?v={i}" for i in ids))
        batch = f.name
    cmd = ["yt-dlp", "--skip-download", "--write-auto-subs", "--sub-langs", "en", "--sub-format", "vtt",
           "--write-info-json", "--sleep-requests", "2", "--sleep-subtitles", "5", "--ignore-errors",
           *cookies, "-P", str(RAW), "-o", "%(upload_date)s-%(id)s.%(ext)s", "-a", batch]
    print(f"fetching {len(ids)} new video(s)…")
    subprocess.run(cmd)  # show yt-dlp progress live
    Path(batch).unlink(missing_ok=True)


def import_dir(src):
    n = 0
    for p in Path(src).expanduser().iterdir():
        m = re.match(r"^(\d{8})-([A-Za-z0-9_-]{11})-.*?\.(en\.vtt|info\.json)$", p.name)
        if m:
            RAW.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, RAW / f"{m.group(1)}-{m.group(2)}.{m.group(3)}")
            n += 1
    print(f"imported {n} file(s) from {src}")


# ---------- conversion ----------

CUE = re.compile(r"^(\d\d):(\d\d):(\d\d)\.\d+ --> ")
TAG = re.compile(r"<[^>]+>")


def vtt_lines(path):
    """Yield (seconds, text) for each new caption line, dropping YouTube's rolling repeats."""
    start, seen = 0, set()
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = CUE.match(raw)
        if m:
            h, mi, s = map(int, m.groups())
            start = h * 3600 + mi * 60 + s
            continue
        if not raw.strip() or raw.startswith(("WEBVTT", "Kind:", "Language:")):
            continue
        text = TAG.sub("", raw).strip()
        if text and text not in seen:
            seen.add(text)
            yield start, text


def stamp(t):
    return f"{t // 3600}:{t % 3600 // 60:02d}:{t % 60:02d}" if t >= 3600 else f"{t // 60:02d}:{t % 60:02d}"


def to_text(vtt, chunk=30):
    out, buf, t0 = [], [], None
    for t, line in vtt_lines(vtt):
        t0 = t if t0 is None else t0
        buf.append(line)
        if t - t0 >= chunk:
            out.append(f"[{stamp(t0)}] " + " ".join(buf))
            buf, t0 = [], None
    if buf:
        out.append(f"[{stamp(t0)}] " + " ".join(buf))
    return out


def slug(title):
    s = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return s[:60].rstrip("-") or "untitled"


def fmt_dur(sec):
    sec = int(sec or 0)
    return f"{sec // 3600}:{sec % 3600 // 60:02d}:{sec % 60:02d}" if sec >= 3600 else f"{sec // 60}:{sec % 60:02d}"


def related(title, desc):
    hay = f"{title} {desc}".lower()
    return sorted({note for kw, note in EVIDENCE.items() if kw in hay})


# ---------- main build ----------

def build():
    videos = {v["id"]: v for v in json.loads(VIDEOS_JSON.read_text())} if VIDEOS_JSON.exists() else {}
    TRANSCRIPTS.mkdir(parents=True, exist_ok=True)
    written = 0
    for info in sorted(RAW.glob("*.info.json")):
        try:
            m = json.loads(info.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        vid = m.get("id", "")
        if not ID_RE.match(vid) or m.get("_type") == "playlist":
            continue
        date = m.get("upload_date") or "00000000"
        title = (m.get("title") or "").strip()
        desc = (m.get("description") or "").strip()
        entry = videos.get(vid, {})
        entry.update({
            "id": vid, "date": f"{date[:4]}-{date[4:6]}-{date[6:]}", "title": title,
            "duration_s": int(m.get("duration") or 0), "url": f"https://www.youtube.com/watch?v={vid}",
            "summary": re.split(r"\n\s*\n", desc, maxsplit=1)[0][:300] if desc else "",
            "related": related(title, desc),
        })
        entry.setdefault("topic", "")    # hand-written one-liner; never overwritten
        entry.setdefault("notes", "")    # archive notes (e.g. source folder link); never overwritten
        vtt = info.with_name(info.name.replace(".info.json", ".en.vtt"))
        if vtt.exists():
            name = f"{date}-{vid}-{slug(title)}.txt"
            header = [f"# {title}", f"# {entry['date']} · {fmt_dur(entry['duration_s'])} · {entry['url']}",
                      "# YouTube auto-generated English captions, cleaned; wording may differ from the audio.", ""]
            (TRANSCRIPTS / name).write_text("\n".join(header + to_text(vtt)) + "\n", encoding="utf-8")
            entry["transcript"] = f"transcripts/{name}"
            written += 1
        else:
            entry.setdefault("transcript", "")
        videos[vid] = entry
    ordered = sorted(videos.values(), key=lambda v: (v["date"], v["id"]))
    VIDEOS_JSON.write_text(json.dumps(ordered, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    update_readme(ordered)
    print(f"{len(ordered)} videos in index; {written} transcripts written to {TRANSCRIPTS.relative_to(ROOT)}")


def update_readme(videos):
    rows = ["| Date | Title | Length | Topic / summary | Related evidence |", "|---|---|---|---|---|"]
    for v in reversed(videos):
        topic = (v.get("topic") or v.get("summary") or "").replace("|", "/").replace("\n", " ")
        if v.get("notes"):
            topic = f"{topic} {v['notes']}".strip()
        rel = ", ".join(f"[{n}](../../02-evidence/{n}.md)" for n in v.get("related", []))
        title = v["title"].replace("|", "/")
        rows.append(f"| {v['date']} | [{title}]({v['url']}) | {fmt_dur(v['duration_s'])} | {topic} | {rel} |")
    block = "\n".join([BEGIN, f"_{len(videos)} videos. Generated by `_tools/youtube_transcripts.py`; do not edit by hand._", "", *rows, END])
    text = README.read_text(encoding="utf-8")
    if BEGIN in text:
        text = re.sub(re.escape(BEGIN) + ".*?" + re.escape(END), lambda _: block, text, flags=re.S)
    else:
        text = text.rstrip("\n") + "\n\n## Video index\n" + block + "\n"
    README.write_text(text, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-fetch", action="store_true", help="skip yt-dlp; rebuild from raw files")
    ap.add_argument("--import", dest="imp", metavar="DIR", help="copy existing .en.vtt/.info.json files from DIR")
    ap.add_argument("--cookies-from-browser", metavar="BROWSER", help="pass through to yt-dlp")
    args = ap.parse_args()
    cookies = ["--cookies-from-browser", args.cookies_from_browser] if args.cookies_from_browser else []
    if args.imp:
        import_dir(args.imp)
    if not args.no_fetch:
        if not shutil.which("yt-dlp"):
            sys.exit("yt-dlp not found (brew install yt-dlp), or run with --no-fetch")
        # raw files are named YYYYMMDD-<11-char id>.info.json; ids may contain '-'
        have = {p.name[9:20] for p in RAW.glob("*.info.json")} if RAW.exists() else set()
        new = [i for i in channel_ids(cookies) if i not in have]
        if new:
            fetch(new, cookies)
        else:
            print("no new videos")
    build()


if __name__ == "__main__":
    main()
