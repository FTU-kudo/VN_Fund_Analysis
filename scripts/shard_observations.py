#!/usr/bin/env python3
"""Losslessly partition the legacy observation ledger; verify rows and backup first."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from vnfa.provenance import OBSERVATION_COLUMNS, OBSERVATION_SHARD_DIR, OBSERVATION_SHARD_MAX_BYTES  # noqa: E402


def _hash_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def _encode_row(row: list[str]) -> bytes:
    s = io.StringIO(newline='')
    csv.writer(s, delimiter=';', lineterminator='\n').writerow(row)
    return s.getvalue().encode('utf-8')


def _rows_and_digest(paths: list[Path]) -> tuple[int, str]:
    h = hashlib.sha256()
    count = 0
    for path in paths:
        with path.open(encoding='utf-8', newline='') as f:
            reader = csv.reader(f, delimiter=';', strict=True)
            if next(reader, None) != OBSERVATION_COLUMNS:
                raise ValueError(f'Invalid observation schema: {path.name}')
            for row in reader:
                if len(row) != len(OBSERVATION_COLUMNS):
                    raise ValueError(f'Invalid observation row width in {path.name}')
                h.update(json.dumps(row, ensure_ascii=False, separators=(',', ':')).encode('utf-8'))
                h.update(b'\n')
                count += 1
    return count, h.hexdigest()


def shard_observations(data_dir: Path, backup: Path, *, dry_run: bool = False,
                       max_bytes: int = OBSERVATION_SHARD_MAX_BYTES) -> dict:
    root = Path(data_dir).resolve()
    source = root / 'research_observations.csv'
    target = root / OBSERVATION_SHARD_DIR
    backup = Path(backup).resolve()
    if not source.is_file() or source.is_symlink():
        raise ValueError('Legacy observation file missing or unsafe')
    if target.exists():
        raise ValueError('Shard directory already exists; refusing to overwrite')
    if backup == source or root in backup.parents:
        raise ValueError('Backup must be outside the data directory')
    if max_bytes <= 0:
        raise ValueError('max_bytes must be positive')
    source_sha = _hash_file(source)
    rows_before, row_sha_before = _rows_and_digest([source])
    with tempfile.TemporaryDirectory(prefix='.obs-shard-', dir=root) as tmp:
        stage = Path(tmp) / OBSERVATION_SHARD_DIR
        stage.mkdir()
        header = _encode_row(OBSERVATION_COLUMNS)
        if len(header) >= max_bytes:
            raise ValueError('Shard limit too small for header')
        paths = []
        output = None
        size = 0
        try:
            with source.open(encoding='utf-8', newline='') as f:
                reader = csv.reader(f, delimiter=';', strict=True)
                if next(reader, None) != OBSERVATION_COLUMNS:
                    raise ValueError('Invalid observation schema')
                for row in reader:
                    data = _encode_row(row)
                    if len(header) + len(data) > max_bytes:
                        raise ValueError('Observation exceeds shard limit')
                    if output is None or size + len(data) > max_bytes:
                        if output:
                            output.close()
                        path = stage / f'part-{len(paths) + 1:06d}.csv'
                        paths.append(path)
                        output = path.open('wb')
                        output.write(header)
                        size = len(header)
                    output.write(data)
                    size += len(data)
            if output is None:
                path = stage / 'part-000001.csv'
                path.write_bytes(header)
                paths.append(path)
        finally:
            if output:
                output.close()
        rows_after, row_sha_after = _rows_and_digest(paths)
        if (rows_after, row_sha_after) != (rows_before, row_sha_before) or _hash_file(source) != source_sha:
            raise ValueError('Rows or source changed during migration; refusing to replace')
        result = {'dry_run': dry_run, 'rows': rows_before, 'source_sha256': source_sha,
                  'ordered_rows_sha256': row_sha_before, 'shards': len(paths),
                  'largest_shard_bytes': max(p.stat().st_size for p in paths)}
        if dry_run:
            return result
        backup.parent.mkdir(parents=True, exist_ok=True)
        if backup.exists():
            if not backup.is_file() or _hash_file(backup) != source_sha:
                raise ValueError('Existing backup differs; refusing to overwrite')
        else:
            shutil.copy2(source, backup)
        if _hash_file(backup) != source_sha or _hash_file(source) != source_sha:
            raise ValueError('Backup or source changed; refusing to replace')
        (stage / 'migration.json').write_text(json.dumps({
            'source_sha256': source_sha, 'ordered_rows_sha256': row_sha_before,
            'rows': rows_before, 'schema': 1,
        }, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        os.replace(stage, target)
        source.unlink()
        result['backup'] = str(backup)
        return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-dir', default=str(ROOT / 'data'))
    parser.add_argument('--backup', required=True, help='Backup path outside data/ and excluded from Git')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    print(json.dumps(shard_observations(Path(args.data_dir), Path(args.backup), dry_run=args.dry_run), ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
