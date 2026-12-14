"""Long-name and empty fixtures for isolated V3 browser regression."""
import argparse
from pathlib import Path
from scripts.scale_preview import assemble, generate
from scripts.scale_release import publish

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--empty", action="store_true")
    args = parser.parse_args()
    rows = [] if args.empty else [
        dict(row, province_code="41", type="sarj", district_id="demo-41-1",
             name="Sentetik " + "ğ" * 503) for row in generate(500)
    ]
    publish(args.root, *assemble(rows))
