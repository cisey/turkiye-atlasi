"""Small, deterministic shared-shell V3 fixture. No real data."""
import argparse
from pathlib import Path
from scripts.scale_preview import assemble, generate, digest
from scripts.scale_release import publish
from scripts.corridor_index import build as build_corridor


def build(root, shell=None):
    rows = []
    for i, row in enumerate(generate(530)):
        if i < 300:
            row.update(province_code="41", type="sarj", district_id="demo-41-1",
                       lat=40.0, lon=30.0)
        elif i < 500:
            row.update(province_code="54", type="gezi", district_id="demo-54-1",
                       lat=40.0 + (i % 10) / 100, lon=30.0 + (i % 20) / 100)
        else:
            code = ("06", "07", "08")[(i - 500) // 10]
            row.update(province_code=code, type="gezi", district_id=f"demo-{code}-1",
                       lat=40.0, lon=30.0)
        rows.append(row)
    index, payload = assemble(rows)
    publish(root, index, payload)
    if shell is not None:
        raw = build_corridor(index, payload)
        with (root / "corridor-index.json").open("xb") as stream:
            stream.write(raw)
        # Pin is in the generated application shell, never in the fetched index.
        html = shell.read_text(encoding="utf-8")
        marker = '<meta charset="utf-8">'
        if html.count(marker) != 1 or 'name="atlas-corridor-pin"' in html:
            raise ValueError("corridor_shell_marker")
        pin = f'<meta name="atlas-corridor-pin" content="{index["release"]}:{digest(raw)}">'
        shell.write_text(html.replace(marker, marker + pin, 1), encoding="utf-8")
    return index


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--shell", type=Path)
    args = parser.parse_args()
    build(args.root, args.shell)
