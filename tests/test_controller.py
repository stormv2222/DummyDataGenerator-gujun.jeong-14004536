import pytest
from unittest.mock import MagicMock, patch
from controllers.dummy_controller import DummyController
from models.record import Record


@pytest.fixture
def mock_repo():
    repo = MagicMock()
    repo.read_all.return_value = []
    return repo


@pytest.fixture
def mock_view():
    return MagicMock()


@pytest.fixture
def mock_watcher():
    watcher = MagicMock()
    watcher._callback = None
    return watcher


@pytest.fixture
def ctrl(mock_repo, mock_view, mock_watcher):
    return DummyController(mock_repo, mock_view, mock_watcher)


# --- 초기화 ---

def test_init_sets_watcher_callback(mock_repo, mock_view, mock_watcher):
    ctrl = DummyController(mock_repo, mock_view, mock_watcher)
    assert mock_watcher._callback == ctrl._on_file_changed


# --- auto_generate_and_insert ---

def test_auto_generate_invalid_schema(ctrl, mock_repo, mock_view):
    mock_view.get_input.side_effect = ['invalid_schema']
    ctrl.auto_generate_and_insert()
    mock_repo.create.assert_not_called()
    mock_view.show_message.assert_called()


def test_auto_generate_invalid_count_string(ctrl, mock_repo, mock_view):
    mock_view.get_input.side_effect = ['employee', 'abc']
    ctrl.auto_generate_and_insert()
    mock_repo.create.assert_not_called()


def test_auto_generate_zero_count(ctrl, mock_repo, mock_view):
    mock_view.get_input.side_effect = ['employee', '0']
    ctrl.auto_generate_and_insert()
    mock_repo.create.assert_not_called()


def test_auto_generate_negative_count(ctrl, mock_repo, mock_view):
    mock_view.get_input.side_effect = ['employee', '-5']
    ctrl.auto_generate_and_insert()
    mock_repo.create.assert_not_called()


def test_auto_generate_inserts_n_records(ctrl, mock_repo, mock_view):
    mock_view.get_input.side_effect = ['employee', '3']
    mock_repo.create.return_value = Record(id=1, fields={})
    ctrl.auto_generate_and_insert()
    assert mock_repo.create.call_count == 3


def test_auto_generate_shows_success_message(ctrl, mock_repo, mock_view):
    mock_view.get_input.side_effect = ['employee', '5']
    mock_repo.create.return_value = Record(id=1, fields={})
    ctrl.auto_generate_and_insert()
    messages = [call.args[0] for call in mock_view.show_message.call_args_list]
    assert any('5건' in m for m in messages)


def test_auto_generate_all_schemas(ctrl, mock_repo, mock_view):
    for schema in ['employee', 'user', 'simple']:
        mock_repo.reset_mock()
        mock_view.reset_mock()
        mock_view.get_input.side_effect = [schema, '2']
        mock_repo.create.return_value = Record(id=1, fields={})
        ctrl.auto_generate_and_insert()
        assert mock_repo.create.call_count == 2


# --- manual_insert ---

def test_manual_insert_invalid_schema(ctrl, mock_repo, mock_view):
    mock_view.get_input.side_effect = ['bad_schema']
    ctrl.manual_insert()
    mock_repo.create.assert_not_called()


def test_manual_insert_employee_creates_one_record(ctrl, mock_repo, mock_view):
    mock_view.get_input.side_effect = ['employee', 'Alice', 'Engineering', 'Senior']
    mock_repo.create.return_value = Record(id=1, fields={'name': 'Alice', 'department': 'Engineering', 'level': 'Senior'})
    ctrl.manual_insert()
    mock_repo.create.assert_called_once_with(
        {'name': 'Alice', 'department': 'Engineering', 'level': 'Senior'}
    )


def test_manual_insert_shows_record_id(ctrl, mock_repo, mock_view):
    mock_view.get_input.side_effect = ['employee', 'Alice', 'Eng', 'Senior']
    mock_repo.create.return_value = Record(id=7, fields={})
    ctrl.manual_insert()
    messages = [call.args[0] for call in mock_view.show_message.call_args_list]
    assert any('ID: 7' in m for m in messages)


def test_manual_insert_user_schema(ctrl, mock_repo, mock_view):
    mock_view.get_input.side_effect = ['user', 'alice', 'alice@example.com', '28']
    mock_repo.create.return_value = Record(id=1, fields={})
    ctrl.manual_insert()
    mock_repo.create.assert_called_once_with(
        {'username': 'alice', 'email': 'alice@example.com', 'age': '28'}
    )


# --- clear_all ---

def test_clear_all_no_records(ctrl, mock_repo, mock_view):
    mock_repo.read_all.return_value = []
    ctrl.clear_all()
    mock_repo.delete.assert_not_called()
    mock_view.show_message.assert_called()


def test_clear_all_confirmed(ctrl, mock_repo, mock_view):
    records = [Record(id=1, fields={}), Record(id=2, fields={})]
    mock_repo.read_all.return_value = records
    mock_view.get_input.return_value = 'y'
    ctrl.clear_all()
    assert mock_repo.delete.call_count == 2
    mock_repo.delete.assert_any_call(1)
    mock_repo.delete.assert_any_call(2)


def test_clear_all_cancelled(ctrl, mock_repo, mock_view):
    mock_repo.read_all.return_value = [Record(id=1, fields={})]
    mock_view.get_input.return_value = 'n'
    ctrl.clear_all()
    mock_repo.delete.assert_not_called()


def test_clear_all_shows_count_message(ctrl, mock_repo, mock_view):
    records = [Record(id=i, fields={}) for i in range(1, 4)]
    mock_repo.read_all.return_value = records
    mock_view.get_input.return_value = 'y'
    ctrl.clear_all()
    messages = [call.args[0] for call in mock_view.show_message.call_args_list]
    assert any('3건' in m for m in messages)


# --- search_records ---

def test_search_no_results(ctrl, mock_repo, mock_view):
    mock_repo.search.return_value = []
    mock_view.get_input.side_effect = ['name', 'zzz']
    ctrl.search_records()
    mock_view.show_record.assert_not_called()


def test_search_with_results(ctrl, mock_repo, mock_view):
    record = Record(id=1, fields={'name': 'Alice'})
    mock_repo.search.return_value = [record]
    mock_view.get_input.side_effect = ['name', 'Alice']
    ctrl.search_records()
    mock_view.show_record.assert_called_once_with(record)


def test_search_passes_key_value_to_repo(ctrl, mock_repo, mock_view):
    mock_repo.search.return_value = []
    mock_view.get_input.side_effect = ['department', 'Engineering']
    ctrl.search_records()
    mock_repo.search.assert_called_once_with('department', 'Engineering')


# --- run ---

def test_run_starts_and_stops_watcher(ctrl, mock_repo, mock_view, mock_watcher):
    mock_view.get_input.return_value = 'q'
    ctrl.run()
    mock_watcher.start.assert_called_once()
    mock_watcher.stop.assert_called_once()


def test_run_stops_watcher_on_exception(ctrl, mock_repo, mock_view, mock_watcher):
    mock_view.get_input.side_effect = RuntimeError('test error')
    with pytest.raises(RuntimeError):
        ctrl.run()
    mock_watcher.stop.assert_called_once()


def test_run_unknown_command(ctrl, mock_repo, mock_view, mock_watcher):
    mock_view.get_input.side_effect = ['x', 'q']
    ctrl.run()
    messages = [call.args[0] for call in mock_view.show_message.call_args_list]
    assert any('올바른 명령어' in m for m in messages)
