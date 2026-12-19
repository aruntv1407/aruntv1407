"""Render public contribution data as an animated GitHub-style SVG heatmap."""
from __future__ import annotations
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "contributions.json"
OUT = ROOT / "contrib-heatmap.svg"
COLORS = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
CELL, GAP, LEFT, TOP = 12, 4, 56, 54

def main() -> None:
    payload = json.loads(DATA.read_text(encoding="utf-8"))
    days = payload.get("days", [])
    if not days:
        raise RuntimeError("No contribution data available.")
    first, last = date.fromisoformat(days[0]["date"]), date.fromisoformat(days[-1]["date"])
    start = date.fromordinal(first.toordinal() - first.weekday())
    by_date = {item["date"]: int(item.get("level", 0)) for item in days}
    weeks = max(1, min(54, ((last - start).days // 7) + 1))
    width, height = LEFT + weeks * (CELL + GAP) + 24, TOP + 7 * (CELL + GAP) + 54
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="GitHub contribution heatmap">',
             '<rect width="100%" height="100%" rx="12" fill="#0d1117"/>',
             '<style>text{font-family:system-ui,sans-serif;fill:#8b949e;font-size:11px}.heading{fill:#c9d1d9;font-size:14px;font-weight:600}</style>',
             f'<text x="{LEFT}" y="24" class="heading">{payload.get("username", "GitHub")} · contributions</text>']
    for label, index in [("Mon", 0), ("Wed", 2), ("Fri", 4)]:
        parts.append(f'<text x="12" y="{TOP + index * (CELL + GAP) + 10}">{label}</text>')
    for offset in range(weeks * 7):
        current = date.fromordinal(start.toordinal() + offset)
        week, weekday = divmod(offset, 7)
        level = max(0, min(4, by_date.get(current.isoformat(), 0)))
        x, y = LEFT + week * (CELL + GAP), TOP + weekday * (CELL + GAP)
        delay = week * 0.018 + weekday * 0.006
        parts.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="3" fill="{COLORS[level]}" opacity="0"><title>{current.isoformat()}: level {level}</title><animate attributeName="opacity" from="0" to="1" begin="{delay:.3f}s" dur=".35s" fill="freeze"/></rect>')
    legend_y = height - 18
    parts.append(f'<text x="{LEFT}" y="{legend_y}">Less</text>')
    for i, color in enumerate(COLORS):
        parts.append(f'<rect x="{LEFT + 36 + i * 18}" y="{legend_y - 10}" width="12" height="12" rx="3" fill="{color}"/>')
    parts.append(f'<text x="{LEFT + 36 + 5 * 18 + 4}" y="{legend_y}">More</text></svg>')
    OUT.write_text("\\n".join(parts) + "\\n", encoding="utf-8")
    print(f"Rendered {weeks} weeks.")

if __name__ == "__main__":
    main()
