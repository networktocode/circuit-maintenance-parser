"""Tests for the anonymize_ips.py script."""

import sys

import pytest

import anonymize_ips

SUCCESS_MESSAGE = "IPv4 and IPv6 addresses have been anonymized."


def run_script(monkeypatch, *args):
    """Run the script's `main` with the given command-line arguments."""
    monkeypatch.setattr(sys, "argv", ["anonymize_ips.py", *args])
    anonymize_ips.main()


def test_file_option_anonymizes_only_that_file(monkeypatch, capsys, tmp_path):
    """`--file` replaces the addresses in the named file, keeps RFC 5737 ones, and leaves its siblings alone."""
    target = tmp_path / "notification.eml"
    target.write_text("Affected: 10.20.30.40 and 192.0.2.7\n", encoding="utf-8")
    sibling = tmp_path / "other.eml"
    sibling.write_text("Affected: 10.20.30.40\n", encoding="utf-8")

    run_script(monkeypatch, "--file", str(target))

    content = target.read_text(encoding="utf-8")
    assert "10.20.30.40" not in content
    assert "192.0.2.7" in content
    assert sibling.read_text(encoding="utf-8") == "Affected: 10.20.30.40\n"
    assert SUCCESS_MESSAGE in capsys.readouterr().out


@pytest.mark.parametrize(
    "args",
    [
        ("--file", "missing.eml"),
        ("--provider", "missing-provider"),
    ],
)
def test_missing_path_exits_with_an_error(monkeypatch, capsys, tmp_path, args):
    """A path that does not exist is reported as an error, with a non-zero exit and no success message."""
    monkeypatch.chdir(tmp_path)

    with pytest.raises(SystemExit) as excinfo:
        run_script(monkeypatch, *args)

    assert excinfo.value.code == 1
    captured = capsys.readouterr()
    assert "Error:" in captured.err
    assert SUCCESS_MESSAGE not in captured.out
