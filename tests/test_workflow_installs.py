"""CI and full-matrix jobs install dependencies with a pinned uv (#229).

Resolution is unchanged from pip (same pyproject constraints); uv only replaces the
installer. Release, docs and canary workflows keep plain ``pip`` on purpose: the
release smoke venvs prove the built wheel and sdist install with the tool end users
run, and the docs build installs from its own Dependabot-pinned requirements file.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]

WORKFLOW_DIR = ROOT / ".github" / "workflows"
UV_ACTION_PREFIX = "astral-sh/setup-uv@"
UV_ACTION_REF = re.compile(rf"{re.escape(UV_ACTION_PREFIX)}([^\s#'\"]*)")
FULL_SHA = re.compile(r"[0-9a-f]{40}")
UV_VERSION = "0.12.17"
# The release gate (integration-full.yml is called by publish.yml) keeps setup-uv's
# event guard (`auto`); routine CI always caches.
WORKFLOWS = {"ci.yml": True, "integration-full.yml": "auto"}
EXPECTED_JOBS = {"ci.yml": 4, "integration-full.yml": 2}
PIP_INSTALL = re.compile(r"\bpip3?\s+install\b")


def _python_jobs() -> list[Any]:
    params = []
    for wf in WORKFLOWS:
        jobs = yaml.safe_load((ROOT / ".github/workflows" / wf).read_text())["jobs"]
        for name, job in jobs.items():
            steps = job.get("steps", [])
            if any("actions/setup-python@" in str(s.get("uses", "")) for s in steps):
                params.append(pytest.param(wf, name, steps, id=f"{wf}:{name}"))
    return params


PYTHON_JOBS = _python_jobs()


def _uv_ref_problem(refs: set[str]) -> str | None:
    """Say what is wrong with the setup-uv refs, without naming the expected SHA (#523).

    Dependabot bumps the action in the workflows only, so the test checks what
    the pin is for: one ref everywhere, and a full commit SHA.
    """
    if len(refs) != 1:
        return f"setup-uv must use one ref everywhere, found {sorted(refs)}"
    ref = next(iter(refs))
    if not FULL_SHA.fullmatch(ref):
        return f"setup-uv must be pinned to a full commit SHA, found {ref!r}"
    return None


def _workflow_uv_refs() -> set[str]:
    return {
        ref
        for path in WORKFLOW_DIR.glob("*.yml")
        for ref in UV_ACTION_REF.findall(path.read_text(encoding="utf-8"))
    }


def test_setup_uv_has_one_full_sha_pin() -> None:
    assert _uv_ref_problem(_workflow_uv_refs()) is None


@pytest.mark.parametrize(
    "refs",
    [{"a" * 40}, {"0123456789abcdef0123456789abcdef01234567"}],
)
def test_a_new_setup_uv_sha_needs_no_test_edit(refs: set[str]) -> None:
    assert _uv_ref_problem(refs) is None


@pytest.mark.parametrize(
    ("refs", "message"),
    [
        ({"a" * 40, "b" * 40}, "one ref"),
        ({"a" * 40, ""}, "one ref"),
        ({""}, "full commit SHA"),
        ({"v10.3.3"}, "full commit SHA"),
        ({"v10"}, "full commit SHA"),
        ({"main"}, "full commit SHA"),
        ({"68559e9"}, "full commit SHA"),
        ({"a" * 39}, "full commit SHA"),
        ({"a" * 41}, "full commit SHA"),
        ({"A" * 40}, "full commit SHA"),
        (set(), "one ref"),
    ],
)
def test_setup_uv_ref_problems_are_reported(refs: set[str], message: str) -> None:
    problem = _uv_ref_problem(refs)
    assert problem is not None
    assert message in problem


@pytest.mark.parametrize(
    ("line", "ref"),
    [
        ("      - uses: astral-sh/setup-uv@abc123 # v10.3.3\n", "abc123"),
        ("      - uses: 'astral-sh/setup-uv@abc123'\n", "abc123"),
        ('      - uses: "astral-sh/setup-uv@v10"\n', "v10"),
        ("      - uses: astral-sh/setup-uv@\n", ""),
    ],
)
def test_workflow_uv_ref_is_read_without_its_comment_or_quotes(line: str, ref: str) -> None:
    assert UV_ACTION_REF.findall(line) == [ref]


def test_python_jobs_are_found() -> None:
    for wf, expected in EXPECTED_JOBS.items():
        assert sum(1 for p in PYTHON_JOBS if p.values[0] == wf) == expected, wf


@pytest.mark.parametrize(("wf", "name", "steps"), PYTHON_JOBS)
def test_job_sets_up_pinned_uv_with_cache(wf: str, name: str, steps: list[Any]) -> None:
    uv = [s for s in steps if str(s.get("uses", "")).startswith(UV_ACTION_PREFIX)]
    assert len(uv) == 1, f"{wf}:{name} needs exactly one setup-uv step"
    assert uv[0]["with"]["version"] == UV_VERSION
    assert uv[0]["with"]["enable-cache"] == WORKFLOWS[wf]
    assert uv[0]["with"]["cache-dependency-glob"] == "pyproject.toml"
    # One cache per job (different install sets). setup-uv follows setup-python and
    # both share one python-version spec, so UV_PYTHON resolves to setup-python's
    # interpreter.
    assert uv[0]["with"]["cache-suffix"] == "${{ github.job }}"
    python = next(s for s in steps if "actions/setup-python@" in str(s.get("uses", "")))
    assert steps.index(python) < steps.index(uv[0]), f"{wf}:{name} set up Python first"
    # The cache key must carry the job's Python spec (e.g. "3.12"), not the patch
    # release `uv python find` reports, which drifts across runner images.
    assert uv[0]["with"]["python-version"] == python["with"]["python-version"]
    assert "cache" not in python.get("with", {}), "pip cache is unused once uv installs"


@pytest.mark.parametrize(("wf", "name", "steps"), PYTHON_JOBS)
def test_job_installs_with_uv_and_logs_versions(wf: str, name: str, steps: list[Any]) -> None:
    runs = [s["run"] for s in steps if "run" in s]
    lines = [line.strip() for run in runs for line in run.splitlines()]
    assert any(line.startswith("uv pip install --system ") for line in lines), name
    # The project and its contributor tools come from the PEP 735 `dev` group (#398).
    project = [line for line in lines if line.startswith("uv pip install ") and " -e " in line]
    assert all(line.endswith("-e . --group dev") for line in project), project
    assert "uv pip freeze --system" in lines, f"{wf}:{name} must log resolved versions"
    for line in lines:
        if PIP_INSTALL.search(line):
            assert line.startswith("uv pip "), f"{wf}:{name} still uses pip: {line}"
