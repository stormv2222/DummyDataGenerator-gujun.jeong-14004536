import pytest
from models.record import Record, RecordRepository


@pytest.fixture
def repo(tmp_path):
    return RecordRepository(str(tmp_path / 'records.json'))


# --- create ---

def test_create_returns_record(repo):
    record = repo.create({'name': 'Alice', 'age': '30'})
    assert isinstance(record, Record)
    assert record.id == 1
    assert record.fields == {'name': 'Alice', 'age': '30'}


def test_create_increments_id(repo):
    r1 = repo.create({'name': 'Alice'})
    r2 = repo.create({'name': 'Bob'})
    assert r1.id == 1
    assert r2.id == 2


def test_create_persists_to_file(tmp_path):
    path = str(tmp_path / 'records.json')
    repo1 = RecordRepository(path)
    repo1.create({'name': 'Alice'})

    repo2 = RecordRepository(path)
    records = repo2.read_all()
    assert len(records) == 1
    assert records[0].fields['name'] == 'Alice'


# --- read_all ---

def test_read_all_empty(repo):
    assert repo.read_all() == []


def test_read_all_returns_all(repo):
    repo.create({'name': 'Alice'})
    repo.create({'name': 'Bob'})
    assert len(repo.read_all()) == 2


def test_read_all_preserves_fields(repo):
    repo.create({'name': 'Alice', 'dept': 'Eng'})
    records = repo.read_all()
    assert records[0].fields == {'name': 'Alice', 'dept': 'Eng'}


# --- read_one ---

def test_read_one_found(repo):
    repo.create({'name': 'Alice'})
    record = repo.read_one(1)
    assert record is not None
    assert record.id == 1
    assert record.fields['name'] == 'Alice'


def test_read_one_not_found(repo):
    assert repo.read_one(999) is None


# --- update ---

def test_update_modifies_field(repo):
    repo.create({'name': 'Alice', 'age': '30'})
    updated = repo.update(1, {'age': '31'})
    assert updated is not None
    assert updated.fields['age'] == '31'
    assert updated.fields['name'] == 'Alice'


def test_update_persists(repo):
    repo.create({'name': 'Alice'})
    repo.update(1, {'name': 'Bob'})
    assert repo.read_one(1).fields['name'] == 'Bob'


def test_update_not_found(repo):
    assert repo.update(999, {'name': 'X'}) is None


# --- delete ---

def test_delete_existing(repo):
    repo.create({'name': 'Alice'})
    assert repo.delete(1) is True
    assert repo.read_all() == []


def test_delete_not_found(repo):
    assert repo.delete(999) is False


def test_delete_only_target(repo):
    repo.create({'name': 'Alice'})
    repo.create({'name': 'Bob'})
    repo.delete(1)
    records = repo.read_all()
    assert len(records) == 1
    assert records[0].fields['name'] == 'Bob'


# --- search ---

def test_search_match(repo):
    repo.create({'name': 'Alice', 'dept': 'Eng'})
    repo.create({'name': 'Bob', 'dept': 'Design'})
    results = repo.search('dept', 'Eng')
    assert len(results) == 1
    assert results[0].fields['name'] == 'Alice'


def test_search_no_match(repo):
    repo.create({'name': 'Alice'})
    assert repo.search('name', 'zzz') == []


def test_search_multiple_matches(repo):
    repo.create({'name': 'Alice', 'dept': 'Eng'})
    repo.create({'name': 'Bob', 'dept': 'Eng'})
    repo.create({'name': 'Carol', 'dept': 'Design'})
    results = repo.search('dept', 'Eng')
    assert len(results) == 2


def test_search_missing_key(repo):
    repo.create({'name': 'Alice'})
    assert repo.search('dept', 'Eng') == []
