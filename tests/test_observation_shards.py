"""Offline lossless migration, rollover and cross-shard compatibility checks."""
import importlib.util
import json
from pathlib import Path

import pandas as pd
import pytest

from vnfa.provenance import OBSERVATION_COLUMNS, ProvenanceStore, make_observation
from vnfa.inventory import build_data_inventory
from vnfa.dashboard_export import _duplicate_count_observations


def migration_module():
    spec = importlib.util.spec_from_file_location('shard_observations', 'scripts/shard_observations.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def observation(i):
    return make_observation(dataset='fund_holdings', fund='F1', record_key=str(i),
        payload={'text': f'Quỹ; "test"\n{i}', 'value': i}, source='fmarket',
        source_reference='/products/1', observed_at='2026-01-02T01:02:03Z',
        effective_date='2025-12-31', observed_date='2026-01-02',
        observed_date_basis='response_observed_at', published_at=None)


def test_lossless_shard_migration_and_cross_shard_append(tmp_path, monkeypatch):
    import vnfa.provenance as prov
    data = tmp_path / 'data'
    store = ProvenanceStore(data)
    source = [observation(i) for i in range(20)]
    assert store.append_observations(source, ingested_at='2026-01-02T02:00:00Z') == 20
    legacy = data / 'research_observations.csv'
    original_bytes = legacy.read_bytes()
    before = store.read_observations()
    backup = tmp_path / 'backup.csv.bak'
    m = migration_module()
    preview = m.shard_observations(data, backup, dry_run=True, max_bytes=1900)
    assert preview['rows'] == 20 and preview['shards'] > 1
    assert legacy.read_bytes() == original_bytes and not backup.exists()
    result = m.shard_observations(data, backup, max_bytes=1900)
    assert backup.read_bytes() == original_bytes and not legacy.exists()
    assert result['ordered_rows_sha256'] == preview['ordered_rows_sha256']
    after = ProvenanceStore(data).read_observations()
    pd.testing.assert_frame_equal(before, after)
    assert list(after.columns) == OBSERVATION_COLUMNS
    assert after.published_at.isna().all()
    assert build_data_inventory(data)['datasets']['research_observations']['row_count'] == 20
    assert _duplicate_count_observations(data) == 0
    with pytest.raises(ValueError, match='missing or unsafe'):
        m.shard_observations(data, backup, max_bytes=1900)
    # Retry across every shard must not duplicate a known ID, and rollover remains bounded.
    monkeypatch.setattr(prov, 'OBSERVATION_SHARD_MAX_BYTES', 1900)
    store = ProvenanceStore(data)
    assert store.append_observations([source[0]], ingested_at='2026-01-03T02:00:00Z') == 0
    assert store.append_observations([observation(i) for i in range(20, 35)]) == 15
    assert len(store.read_observations()) == 35
    assert all(p.stat().st_size <= 1900 for p in (data / 'research_observations').glob('*.csv'))


def test_migration_refuses_bad_schema_and_never_loses_input(tmp_path):
    data = tmp_path / 'data'; data.mkdir()
    legacy = data / 'research_observations.csv'
    legacy.write_text('wrong;header\nvalue;value\n', encoding='utf-8')
    before = legacy.read_bytes()
    with pytest.raises(ValueError, match='schema'):
        migration_module().shard_observations(data, tmp_path / 'copy.bak')
    assert legacy.read_bytes() == before
    assert not (data / 'research_observations').exists()


def test_budget_scans_all_shards_and_includes_legacy(tmp_path):
    spec = importlib.util.spec_from_file_location('budget_shards', 'scripts/check_data_budget.py')
    budget = importlib.util.module_from_spec(spec); spec.loader.exec_module(budget)
    data = tmp_path / 'data'; data.mkdir(); shards = data / 'research_observations'; shards.mkdir()
    point = observation(1); point.update(dataset='nav_history', record_key='2026-01-01', coverage_type='history_endpoint')
    pd.DataFrame([point], columns=OBSERVATION_COLUMNS).to_csv(data / 'research_observations.csv', sep=';', index=False)
    pd.DataFrame([observation(2)], columns=OBSERVATION_COLUMNS).to_csv(shards / 'part-000001.csv', sep=';', index=False)
    point2 = dict(point); point2['observation_id'] = 'another'
    pd.DataFrame([point2], columns=OBSERVATION_COLUMNS).to_csv(shards / 'part-000002.csv', sep=';', index=False)
    result = budget.evaluate_data_budget(data)
    assert result['point_level_nav_observations'] == 2 and result['status'] == 'fail'
    assert build_data_inventory(data)['datasets']['research_observations']['row_count'] == 3


def test_dashboard_provenance_is_preserved_after_sharding(tmp_path):
    from vnfa.dashboard_export import export_dashboard
    data = tmp_path / 'data'
    store = ProvenanceStore(data)
    assert store.append_observations([observation(i) for i in range(9)]) == 9
    kwargs = {'generated_at': '2026-01-03T00:00:00Z', 'reference_date': '2026-01-03'}
    export_dashboard(data, tmp_path / 'before', **kwargs)
    migration_module().shard_observations(data, tmp_path / 'copy.csv.bak', max_bytes=1500)
    export_dashboard(data, tmp_path / 'after', **kwargs)
    before = json.loads((tmp_path / 'before' / 'data_quality_summary.json').read_text())
    after = json.loads((tmp_path / 'after' / 'data_quality_summary.json').read_text())
    assert before['summary']['issues'] == after['summary']['issues']
    assert before['summary']['duplicate_checks']['observation_id'] == 0
    assert after['summary']['duplicate_checks']['observation_id'] == 0
    assert any(issue['issue_id'] == 'publication_time_unknown' and issue['affected_records'] == 9
               for issue in after['summary']['issues'])
    assert all(path.startswith('research_observations/part-') for path in after['source_paths'])


def test_interrupted_migration_blocks_reads_and_writes(tmp_path):
    from vnfa.provenance import ProvenanceSchemaError
    data = tmp_path / 'data'; store = ProvenanceStore(data)
    store.append_observations([observation(1)])
    shards = data / 'research_observations'; shards.mkdir()
    (shards / 'migration.json').write_text('{}')
    with pytest.raises(ProvenanceSchemaError, match='Incomplete observation migration'):
        store.read_observations()
    with pytest.raises(ProvenanceSchemaError, match='Incomplete observation migration'):
        store.append_observations([observation(2)])
    with pytest.raises(ProvenanceSchemaError, match='Incomplete observation migration'):
        build_data_inventory(data)
