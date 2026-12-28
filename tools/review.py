"""Independent text reviews through the review agent (docs/decisions.md D7), several at a time.

    python -X utf8 tools/review.py pairs b004,b005 b006 ...   one review per argument -> work/review/<name>.md
    python -X utf8 tools/review.py story [NN ..]              story pass: chapters of work/qa/story/chapters (default: every
                                                              chapter with no report on its current text) ->
                                                              work/qa/story/reports/
    python -X utf8 tools/review.py verdicts [NN ..]           reports -> work/qa/story/verdicts/, Minors -> docs/polish.md;
                                                              a report on another version of its chapter is refused
    options: --jobs 4  --agent codex

The agent can't open files, so each prompt carries the brief, the glossary, the story's part of the style reference and
synopsis, and the text. The first line of a story report holds the SHA-1 of the chapter text that was sent, so a verdict can
only come from a review of the current text. After a script edit: `batches.py chapters`, `qa_gate.py init`, story, verdicts.
"""
import argparse
import hashlib
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORY = ROOT / "work/qa/story"
STORIES = {"1": "Jeweled Memories", "2": "Lilith Does Her Best!", "3": "Craymel Detective!"}
STAMP = "<!-- reviewed chapter sha1: {} -->\n"


def part(doc, title):
    """The `# title` part of a docs file."""
    m = re.search(rf"^# {re.escape(title)}\n.*?(?=^# |\Z)", (ROOT / doc).read_text(encoding="utf-8"), re.S | re.M)
    return m[0] if m else ""


def title_of(text):
    ids = re.findall(r"^>> (\S+)", text, re.M)
    if not ids or not re.match(r"\d{5}:", ids[0]):
        return None
    return STORIES.get(ids[0][0], "Skits")


def prompt(brief, text, name):
    title = title_of(text)
    bits = [(ROOT / brief).read_text(encoding="utf-8"),
            "You can't open files: everything named in the brief is below. Reply with the report only.",
            "===== glossary.md =====", (ROOT / "glossary.md").read_text(encoding="utf-8")]
    if title:
        bits += ["===== docs/style-reference.md (this story) =====", part("docs/style-reference.md", title),
                 "===== docs/synopsis.md (this story) =====", part("docs/synopsis.md", title)]
    return "\n\n".join(bits + [f"===== {name} =====", text])


def reviewed(report):
    """SHA-1 of the chapter text a story report was written on, None without a report or a stamp."""
    if not report.is_file():
        return None
    m = re.match(re.escape(STAMP).replace(re.escape("{}"), "([0-9a-f]{40})"), report.read_text(encoding="utf-8"))
    return m and m[1]


def stale(story=STORY):
    """Chapters whose report is missing or was written on another version of the text."""
    return [p for p in sorted((story / "chapters").glob("*.txt"))
            if reviewed(story / f"reports/{p.stem}.md") != hashlib.sha1(p.read_bytes()).hexdigest()]


def unread(story=STORY):
    """Chapters without a verdict taken from a report on the current text: a stale report, or a verdict older than it."""
    refused, out = set(stale(story)), []
    for path in sorted((story / "chapters").glob("*.txt")):
        report, verdict = story / f"reports/{path.stem}.md", story / f"verdicts/{path.stem}.tsv"
        if path in refused or not verdict.is_file() or verdict.stat().st_mtime < report.stat().st_mtime:
            out.append(path.stem)
    return out


def run(job):
    name, brief, data, out, agent, stamp = job
    out.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/skill.py"), "review_agent.py", agent, "--out", str(out)],
                       input=prompt(brief, data.decode("utf-8"), name).encode(), capture_output=True, cwd=ROOT)
    if stamp and not r.returncode:
        report = out.read_text(encoding="utf-8")
        out.write_text(STAMP.format(hashlib.sha1(data).hexdigest()) + report, encoding="utf-8", newline="\n")
    print(f"{name}: exit {r.returncode}, {out.stat().st_size if out.exists() else 0} bytes", flush=True)
    if r.returncode:
        print(r.stderr.decode(errors="replace")[-600:], flush=True)
    return r.returncode


def verdicts(names, story=STORY, polish=ROOT / "docs/polish.md"):
    """A verdict for every chapter in names (default: all) from its report; 1 if any report is not on the current text."""
    refused, failed = set(stale(story)), 0
    for path in sorted((story / "chapters").glob("*.txt")):
        if names and path.name[:2] not in names:
            continue
        if path in refused:
            print(f"{path.stem}: refused, no report on the current text")
            failed = 1
            continue
        failed |= subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/skill.py"), "qa_gate.py", "verdict",
                                  str(story / f"reports/{path.stem}.md"), str(story / f"verdicts/{path.stem}.tsv"),
                                  "--polish", str(polish)], cwd=ROOT).returncode
    return failed


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", choices=["pairs", "story", "verdicts"])
    ap.add_argument("names", nargs="*")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--agent", default="codex")
    a = ap.parse_args()
    if a.kind == "verdicts":
        return verdicts(a.names)
    jobs = []
    if a.kind == "pairs":
        for group in a.names:
            batches = group.split(",")
            name = "_".join(batches)
            path = ROOT / f"work/review/{name}.txt"
            subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/batches.py"), "pairs", *batches, "--out", str(path)],
                           check=True, stdout=subprocess.DEVNULL)
            jobs.append((name, "docs/reviewer-brief.md", path.read_bytes(), path.with_suffix(".md"), a.agent, False))
    else:
        for path in sorted((STORY / "chapters").glob("*.txt")) if a.names else stale():
            if not a.names or path.name[:2] in a.names:
                jobs.append((path.stem, "docs/story-reviewer-brief.md", path.read_bytes(),
                             STORY / f"reports/{path.stem}.md", a.agent, True))
    with ThreadPoolExecutor(a.jobs) as pool:
        return max(pool.map(run, jobs), default=0)


if __name__ == "__main__":
    raise SystemExit(main())
