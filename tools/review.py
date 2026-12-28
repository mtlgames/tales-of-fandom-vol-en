"""Independent text reviews through the review agent (docs/decisions.md D7), several at a time.

    python -X utf8 tools/review.py pairs b004,b005 b006 ...   one review per argument -> work/review/<name>.md
    python -X utf8 tools/review.py story [NN ..]              story pass: chapters of work/qa/story/chapters (default: all
                                                              that `qa_gate.py todo` lists) -> work/qa/story/reports/
    options: --jobs 4  --agent codex

The agent can't open files, so each prompt carries the brief, the glossary, the story's part of the style reference and
synopsis, and the text. Verdicts are written afterwards with `qa_gate.py verdict` (docs/status.md).
"""
import argparse
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORIES = {"1": "Jeweled Memories", "2": "Lilith Does Her Best!", "3": "Craymel Detective!"}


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


def run(job):
    name, brief, text, out, agent = job
    out.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/skill.py"), "review_agent.py", agent, "--out", str(out)],
                       input=prompt(brief, text, name).encode(), capture_output=True, cwd=ROOT)
    print(f"{name}: exit {r.returncode}, {out.stat().st_size if out.exists() else 0} bytes", flush=True)
    if r.returncode:
        print(r.stderr.decode(errors="replace")[-600:], flush=True)
    return r.returncode


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", choices=["pairs", "story"])
    ap.add_argument("names", nargs="*")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--agent", default="codex")
    a = ap.parse_args()
    jobs = []
    if a.kind == "pairs":
        for group in a.names:
            batches = group.split(",")
            name = "_".join(batches)
            path = ROOT / f"work/review/{name}.txt"
            subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/batches.py"), "pairs", *batches, "--out", str(path)],
                           check=True, stdout=subprocess.DEVNULL)
            jobs.append((name, "docs/reviewer-brief.md", path.read_text(encoding="utf-8"), path.with_suffix(".md"), a.agent))
    else:
        for path in sorted((ROOT / "work/qa/story/chapters").glob("*.txt")):
            if not a.names or path.name[:2] in a.names:
                jobs.append((path.stem, "docs/story-reviewer-brief.md", path.read_text(encoding="utf-8"),
                             ROOT / f"work/qa/story/reports/{path.stem}.md", a.agent))
    with ThreadPoolExecutor(a.jobs) as pool:
        return max(pool.map(run, jobs), default=0)


if __name__ == "__main__":
    raise SystemExit(main())
