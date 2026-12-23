"""Checks for Windows-focused release packaging and checksum coverage."""

from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_release_workflow_focuses_on_windows_artifacts_and_checksums():
    text = (REPO_ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
    assert "Ravaan-Setup-*.exe" in text
    assert "Ravaan-*.zip" in text
    assert "SHA256SUMS.txt" in text
    assert "macos-latest" not in text
    assert "build-posix" not in text


def test_offline_packaging_doc_distinguishes_checksum_from_signing():
    doc = (REPO_ROOT / "docs" / "OFFLINE_PACKAGING.md").read_text(encoding="utf-8")
    assert "Ravaan-CLI-Dev-linux-" in doc
    assert "SHA-256" in doc
    assert "Pillow" in doc
