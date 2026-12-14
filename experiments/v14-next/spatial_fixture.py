"""Separate synthetic spatial fixture; no external geodata or real locations."""
import sys
from scripts.scale_preview import generate, assemble
from scripts.scale_release import publish

def rows():
    for i, row in enumerate(generate(10000, skew=True)):
        # Deterministic artificial coordinates across the bounding rectangle.
        yield dict(row, lat=35+(i%81)/10, lon=25+((i*17)%211)/10)

if __name__ == "__main__":
    index=publish(sys.argv[1], *assemble(rows()))
    print("SCALE SPATIAL", index["count"], index["release"])
