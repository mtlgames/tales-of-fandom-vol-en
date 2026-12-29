"""check.py: the repo's one-command check, run by the pre-commit hook. Exit 0 only when every step passes.

pytest without the `slow` marker (disc builds and emulator runs), the text lint once batches.py exists, and the graphics
check (gfx.py: every image redrawn or listed as having no Japanese), all at the same time."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTEST = ["-m", "pytest", "-q", "-m", "not slow"]
TESTS = [[*PYTEST, "tests/test_writes.py"], [*PYTEST, "tests", "--ignore", "tests/test_writes.py"]]  # equal halves
STEPS = list(TESTS)
if (ROOT / "tools/batches.py").is_file():
    STEPS.append(["tools/batches.py", "lint"])
STEPS.append(["tools/gfx.py", "check"])

if __name__ == "__main__":
    running = [subprocess.Popen([sys.executable, "-X", "utf8", *step], cwd=ROOT) for step in STEPS]
    sys.exit(max([process.wait() != 0 for process in running]))
