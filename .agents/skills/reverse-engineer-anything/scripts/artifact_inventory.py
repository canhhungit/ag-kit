#!/usr/bin/env python3
"""Offline SHA-256 artifact inventory; never executes inspected files."""
import argparse
import hashlib
import json
from pathlib import Path


def inventory(root):
    root = root.resolve()
    if not root.is_dir():
        raise ValueError('Input must be a directory')
    records = []
    for path in sorted(root.rglob('*')):
        if not path.is_file() or path.is_symlink():
            continue
        digest = hashlib.sha256()
        try:
            with path.open('rb') as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                    digest.update(chunk)
            records.append({'path': str(path.relative_to(root)), 'bytes': path.stat().st_size, 'sha256': digest.hexdigest()})
        except OSError as exc:
            records.append({'path': str(path.relative_to(root)), 'error': str(exc)})
    return records


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('directory', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = json.dumps(inventory(args.directory), indent=2, ensure_ascii=False)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(result + '\n', encoding='utf-8')
    else:
        print(result)


if __name__ == '__main__':
    main()
