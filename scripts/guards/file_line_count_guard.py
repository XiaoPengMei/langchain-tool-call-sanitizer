from pathlib import Path


MAX_LINES = 400


def main() -> int:
    for path in Path("src").rglob("*.py"):
        line_count = len(path.read_text().splitlines())
        if line_count > MAX_LINES:
            raise SystemExit(f"{path} exceeds {MAX_LINES} lines")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
