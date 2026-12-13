import argparse
import json
from pathlib import Path
import math


def audit(root):
    files = sorted(root.glob('*.json'))
    report = {'files': len(files), 'records': 0, 'bytes': 0, 'errors': [], 'duplicate_ids': 0, 'bad_coordinates': 0}
    seen = set()
    provinces = set()
    for path in files:
        try:
            raw = path.read_bytes()
            report['bytes'] += len(raw)
            data = json.loads(raw)
            if data.get('schema_version') != 2 or not isinstance(data.get('I'), list) or not isinstance(data.get('il'), str):
                raise ValueError('schema')
            province = data['il']
            if province in provinces:
                report['errors'].append(path.name + ': duplicate province')
            provinces.add(province)
            for row in data['I']:
                report['records'] += 1
                ident = row.get('id')
                if not isinstance(ident, str) or not ident:
                    report['errors'].append(path.name + ': missing id')
                elif ident in seen:
                    report['duplicate_ids'] += 1
                else:
                    seen.add(ident)
                x, y = row.get('e'), row.get('b')
                if not all(type(v) in (int, float) and math.isfinite(v) for v in (x, y)) or not (35 <= x <= 43 and 25 <= y <= 46):
                    report['bad_coordinates'] += 1
        except (ValueError, OSError, AttributeError, TypeError) as exc:
            report['errors'].append(path.name + ': ' + type(exc).__name__)
    report['provinces'] = len(provinces)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('directory', type=Path)
    parser.add_argument('--expected', type=int, default=81)
    args = parser.parse_args()
    result = audit(args.directory)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(int(result['provinces'] != args.expected or bool(result['errors'] or result['duplicate_ids'] or result['bad_coordinates'])))
