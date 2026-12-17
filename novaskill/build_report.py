import json
from pathlib import Path

from novaskill.report import build_report


def write_report(target: Path | None = None) -> Path:
    path = target or Path(__file__).resolve().parents[1] / "web" / "report.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = build_report()
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path


def main() -> None:
    write_report()


if __name__ == "__main__":
    main()
