"""``demos/record_demo.sh`` replaces ``docs/demo.gif`` only after a good render (#596).

The script runs for real in a copy of the repository layout, with fake
``asciinema``, ``python`` and ``agg`` first on ``PATH``, so no CUBRID, asciinema
or agg is needed.
"""

from __future__ import annotations

import os
import shutil
import signal
import stat
import subprocess
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "demos" / "record_demo.sh"
ORIGINAL = b"GIF89a-original-known-good"
RENDERED = b"GIF89a-freshly-rendered"

pytestmark = pytest.mark.skipif(shutil.which("bash") is None, reason="bash is not installed")

FAKE_ASCIINEMA = r"""#!/usr/bin/env bash
# asciinema rec ... --command CMD CAST: runs CMD, then writes the cast
cmd=""
while [ "$#" -gt 1 ]; do
  if [ "$1" = "--command" ]; then cmd="$2"; shift; fi
  shift
done
bash -c "$cmd" >/dev/null
printf '{"version": 2}\n' > "$1"
"""

FAKE_PYTHON = r"""#!/usr/bin/env bash
exit "${FAKE_DEMO_EXIT:-0}"
"""

FAKE_AGG = r"""#!/usr/bin/env bash
out="${!#}"
echo "$out" >> "$FAKE_AGG_LOG"
case "$FAKE_AGG_MODE" in
  ok) printf 'GIF89a-freshly-rendered' > "$out" ;;
  fail) printf 'GIF8' > "$out"; exit 1 ;;
  silent) ;;
  remove) rm -f "$out" ;;
  hang) printf 'GIF8' > "$out"; : > "$FAKE_AGG_STARTED"; sleep 30 ;;
esac
"""


@pytest.fixture
def layout(tmp_path: Path) -> dict[str, Path]:
    repo = tmp_path / "repo"
    (repo / "demos").mkdir(parents=True)
    (repo / "docs").mkdir()
    shutil.copy2(SCRIPT, repo / "demos" / "record_demo.sh")
    (repo / "docs" / "demo.gif").write_bytes(ORIGINAL)
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for name, body in (("asciinema", FAKE_ASCIINEMA), ("python", FAKE_PYTHON), ("agg", FAKE_AGG)):
        fake = bin_dir / name
        fake.write_text(body)
        fake.chmod(0o755)
    return {
        "repo": repo,
        "bin": bin_dir,
        "log": tmp_path / "agg.log",
        "started": tmp_path / "agg.started",
    }


def _env(layout: dict[str, Path], agg_mode: str, demo_exit: int = 0) -> dict[str, str]:
    return {
        **os.environ,
        "PATH": f"{layout['bin']}{os.pathsep}{os.environ['PATH']}",
        "FAKE_AGG_MODE": agg_mode,
        "FAKE_AGG_LOG": str(layout["log"]),
        "FAKE_AGG_STARTED": str(layout["started"]),
        "FAKE_DEMO_EXIT": str(demo_exit),
    }


def _run(
    layout: dict[str, Path], agg_mode: str, demo_exit: int = 0
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["bash", str(layout["repo"] / "demos" / "record_demo.sh")],
        env=_env(layout, agg_mode, demo_exit),
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )


def _agg_calls(layout: dict[str, Path]) -> list[str]:
    return layout["log"].read_text().splitlines() if layout["log"].exists() else []


def _docs(layout: dict[str, Path]) -> list[str]:
    return sorted(p.name for p in (layout["repo"] / "docs").iterdir())


def test_successful_render_replaces_the_gif_once(layout: dict[str, Path]) -> None:
    result = _run(layout, "ok")

    assert result.returncode == 0, result.stderr
    gif = layout["repo"] / "docs" / "demo.gif"
    assert gif.read_bytes() == RENDERED
    assert stat.S_IMODE(gif.stat().st_mode) == 0o644
    calls = _agg_calls(layout)
    assert len(calls) == 1
    # rendered beside the published file, never straight into it
    assert Path(calls[0]).parent.name == "docs"
    assert Path(calls[0]).name != "demo.gif"
    assert _docs(layout) == ["demo.gif"]


@pytest.mark.parametrize(
    ("agg_mode", "message"),
    [
        ("fail", ""),  # partial output, then a non-zero exit
        ("silent", "agg wrote no GIF"),  # exit 0 with nothing written
        ("remove", "agg wrote no GIF"),  # exit 0 with the output missing
    ],
)
def test_bad_render_keeps_the_published_gif(
    layout: dict[str, Path], agg_mode: str, message: str
) -> None:
    result = _run(layout, agg_mode)

    assert result.returncode != 0
    assert message in result.stderr
    assert (layout["repo"] / "docs" / "demo.gif").read_bytes() == ORIGINAL
    assert _docs(layout) == ["demo.gif"]


def test_failed_demo_skips_the_render(layout: dict[str, Path]) -> None:
    result = _run(layout, "ok", demo_exit=3)

    assert result.returncode == 1
    assert "docs/demo.gif not changed" in result.stderr
    assert _agg_calls(layout) == []
    assert (layout["repo"] / "docs" / "demo.gif").read_bytes() == ORIGINAL
    assert _docs(layout) == ["demo.gif"]


def test_interrupted_render_keeps_the_published_gif(layout: dict[str, Path]) -> None:
    proc = subprocess.Popen(
        ["bash", str(layout["repo"] / "demos" / "record_demo.sh")],
        env=_env(layout, "hang"),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    try:
        deadline = time.monotonic() + 15
        while not layout["started"].exists():
            assert time.monotonic() < deadline, "agg never started"
            assert proc.poll() is None, "script exited before agg started"
            time.sleep(0.05)
        # what a terminal's Ctrl-C or a CI cancel does: signal the whole group
        os.killpg(proc.pid, signal.SIGTERM)
        returncode = proc.wait(timeout=15)
    finally:
        if proc.poll() is None:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()

    assert returncode != 0
    assert (layout["repo"] / "docs" / "demo.gif").read_bytes() == ORIGINAL
    assert _docs(layout) == ["demo.gif"]
