import pytest
from unittest.mock import patch
from views.monitor_view import MonitorView
from models.record import Record


@pytest.fixture
def view():
    return MonitorView()


@pytest.fixture
def record():
    return Record(id=1, fields={'name': 'Alice', 'department': 'Engineering'})


@pytest.fixture
def records():
    return [
        Record(id=1, fields={'name': 'Alice', 'department': 'Engineering'}),
        Record(id=2, fields={'name': 'Bob', 'department': 'Design'}),
    ]


# --- show_message ---

def test_show_message_prints_text(view, capsys):
    view.show_message('테스트 메시지')
    assert '테스트 메시지' in capsys.readouterr().out


# --- show_record ---

def test_show_record_prints_id(view, capsys, record):
    view.show_record(record)
    assert 'ID: 1' in capsys.readouterr().out


def test_show_record_prints_fields(view, capsys, record):
    view.show_record(record)
    out = capsys.readouterr().out
    assert 'Alice' in out
    assert 'Engineering' in out


# --- show_dashboard ---

def test_show_dashboard_header(view, capsys):
    with patch.object(view, '_clear'):
        view.show_dashboard([], '2026-05-08 10:00:00')
    out = capsys.readouterr().out
    assert 'DummyDataGenerator' in out
    assert '2026-05-08 10:00:00' in out


def test_show_dashboard_record_count(view, capsys, records):
    with patch.object(view, '_clear'):
        view.show_dashboard(records, '2026-05-08 10:00:00')
    assert '2건' in capsys.readouterr().out


def test_show_dashboard_empty_message(view, capsys):
    with patch.object(view, '_clear'):
        view.show_dashboard([], '2026-05-08 10:00:00')
    assert '저장된 데이터가 없습니다' in capsys.readouterr().out


def test_show_dashboard_shows_records(view, capsys, records):
    with patch.object(view, '_clear'):
        view.show_dashboard(records, '2026-05-08 10:00:00')
    out = capsys.readouterr().out
    assert 'Alice' in out
    assert 'Bob' in out


def test_show_dashboard_menu_commands(view, capsys):
    with patch.object(view, '_clear'):
        view.show_dashboard([], '2026-05-08 10:00:00')
    out = capsys.readouterr().out
    assert '(a)자동생성' in out
    assert '(m)수동입력' in out
    assert '(c)전체삭제' in out
    assert '(s)검색' in out
    assert '(q)종료' in out


def test_show_dashboard_field_list(view, capsys, records):
    with patch.object(view, '_clear'):
        view.show_dashboard(records, '2026-05-08 10:00:00')
    out = capsys.readouterr().out
    assert 'name' in out
    assert 'department' in out


def test_show_dashboard_empty_field_placeholder(view, capsys):
    with patch.object(view, '_clear'):
        view.show_dashboard([], '2026-05-08 10:00:00')
    assert '필드: -' in capsys.readouterr().out


# --- get_input ---

def test_get_input_strips_whitespace(view):
    with patch('builtins.input', return_value='  hello  '):
        assert view.get_input('> ') == 'hello'


def test_get_input_returns_value(view):
    with patch('builtins.input', return_value='employee'):
        assert view.get_input('스키마: ') == 'employee'
