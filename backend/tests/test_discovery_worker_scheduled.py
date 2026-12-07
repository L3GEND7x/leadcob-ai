"""Scheduled enrichment must stay bounded, observable and opt-in."""
from contextlib import nullcontext
import json
import sys

import pytest

from app.jobs import discover_contacts as worker


def _counts(**changes):
    result = {key: 0 for key in ('queued', 'running', 'completed', 'failed', 'skipped')}
    result.update(changes)
    return result


def _configure(monkeypatch, diagnostics, processed):
    monkeypatch.setattr(worker.settings, 'app_env', 'development')
    monkeypatch.setattr(worker.settings, 'contact_discovery_worker_enabled', True)
    monkeypatch.setattr(worker, 'SessionLocal', lambda: nullcontext(object()))
    monkeypatch.setattr(worker, 'diagnostics', lambda db: {'counts': next(diagnostics)})
    monkeypatch.setattr(worker, 'prune_heartbeats', lambda db: None)
    monkeypatch.setattr(worker, 'record_heartbeat', lambda *args: None)
    monkeypatch.setattr(worker.signal, 'signal', lambda *args: None)
    monkeypatch.setattr(worker, 'process', lambda *args, **kwargs: processed)


def test_scheduled_worker_disabled_fails_without_database_or_collection(monkeypatch, capsys):
    monkeypatch.setattr(sys, 'argv', ['worker', '--scheduled', '--max-items', '3'])
    monkeypatch.setattr(worker.settings, 'app_env', 'development')
    monkeypatch.setattr(worker.settings, 'contact_discovery_worker_enabled', False)
    monkeypatch.setattr(worker, 'SessionLocal', lambda: (_ for _ in ()).throw(
        AssertionError('disabled schedule must not open the database')))
    monkeypatch.setattr(worker, 'process', lambda *args, **kwargs: (_ for _ in ()).throw(
        AssertionError('disabled schedule must not process the queue')))

    with pytest.raises(SystemExit) as exc:
        worker.main()

    assert exc.value.code == 1
    report = json.loads(capsys.readouterr().out)
    assert report == {
        'status': 'disabled', 'max_items': 3, 'attempts_processed': 0,
        'collection_attempted': False, 'outreach_sent': False,
    }


def test_scheduled_worker_reports_idle_queue_as_success(monkeypatch, capsys):
    monkeypatch.setattr(sys, 'argv', ['worker', '--scheduled', '--max-items', '3'])
    _configure(monkeypatch, iter([_counts(), _counts()]), processed=0)

    worker.main()

    report = json.loads(capsys.readouterr().out)
    assert report['status'] == 'idle'
    assert report['attempts_processed'] == 0
    assert report['collection_attempted'] is False
    assert report['outreach_sent'] is False


def test_scheduled_worker_reports_resolved_items(monkeypatch, capsys):
    monkeypatch.setattr(sys, 'argv', ['worker', '--scheduled', '--max-items', '2'])
    _configure(monkeypatch, iter([_counts(queued=2), _counts(completed=1, skipped=1)]),
               processed=2)

    worker.main()

    report = json.loads(capsys.readouterr().out)
    assert report['status'] == 'completed'
    assert report['attempts_processed'] == 2
    assert report['terminal_items'] == 2
    assert report['queue_before']['queued'] == 2
    assert report['queue_after']['completed'] == 1


def test_scheduled_worker_exits_partial_when_attempt_is_requeued(monkeypatch, capsys):
    monkeypatch.setattr(sys, 'argv', ['worker', '--scheduled', '--max-items', '1'])
    _configure(monkeypatch, iter([_counts(queued=1), _counts(queued=1)]), processed=1)

    with pytest.raises(SystemExit) as exc:
        worker.main()

    assert exc.value.code == 2
    report = json.loads(capsys.readouterr().out)
    assert report['status'] == 'partial'
    assert report['attempts_processed'] == 1
    assert report['terminal_items'] == 0


def test_scheduled_worker_rejects_massive_batch(monkeypatch):
    monkeypatch.setattr(sys, 'argv', ['worker', '--scheduled', '--max-items', '21'])
    with pytest.raises(SystemExit) as exc:
        worker.main()
    assert exc.value.code == 2
