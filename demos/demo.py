"""Demonstration script inspecting Engelbart's systems taxonomy and archive stats."""

from __future__ import annotations

from photon_platform.engelbart import run


def main() -> None:
    """Run summary and systems overview."""
    run(["summary"])
    print()
    run(["systems"])


if __name__ == "__main__":
    main()
