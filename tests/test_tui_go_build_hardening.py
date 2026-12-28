from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from strix.interface.tui.runtime import GoTuiPreActivationError, GoTuiRuntime


if TYPE_CHECKING:
    from pathlib import Path


def test_harden_go_build_pins_environment_and_reads_mod(tmp_path: Path) -> None:
    command = ["go", "run", "./cmd/strix-tui"]
    env = {"PATH": "/usr/bin", "GOFLAGS": "-toolexec=/evil", "GOTOOLCHAIN": "path"}

    hardened = GoTuiRuntime.harden_go_build(command, env, tmp_path)

    # Inherited build-control variables are neutralised.
    assert env["GOFLAGS"] == ""
    assert env["GOWORK"] == "off"
    assert env["GOENV"] == "off"
    assert env["GOTOOLCHAIN"] == "local"
    # PATH (needed to find the go toolchain) is left alone.
    assert env["PATH"] == "/usr/bin"
    # The build is read-only and the subcommand is preserved.
    assert hardened == ["go", "run", "-mod=readonly", "./cmd/strix-tui"]


def test_harden_go_build_refuses_planted_go_work(tmp_path: Path) -> None:
    (tmp_path / "go.work").write_text("go 1.24.0\n", encoding="utf-8")
    command = ["go", "run", "./cmd/strix-tui"]

    with pytest.raises(GoTuiPreActivationError, match=r"go\.work"):
        GoTuiRuntime.harden_go_build(command, {}, tmp_path)
