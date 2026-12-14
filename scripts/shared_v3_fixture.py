"""Small, deterministic shared-shell V3 fixture. No real data."""
import argparse
from pathlib import Path
from scripts.scale_preview import assemble, generate
from scripts.scale_release import publish


def build(root):
    rows = []
    for i, row in enumerate(generate(500)):
        if i < 300:
            row.update(province_code="41", type="sarj", district_id="demo-41-1",
                       lat=40.0, lon=30.0)
        else:
            row.update(province_code="54", type="gezi", district_id="demo-54-1",
                       lat=40.0 + (i % 10) / 100, lon=30.0 + (i % 20) / 100)
        rows.append(row)
    return publish(root, *assemble(rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    build(parser.parse_args().root)
