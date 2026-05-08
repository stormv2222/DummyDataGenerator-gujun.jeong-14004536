import pytest
from generator.schema import FieldDef, DEFAULT_SCHEMAS
from generator.engine import DummyGenerator


@pytest.fixture
def employee_gen():
    return DummyGenerator(DEFAULT_SCHEMAS['employee'])


@pytest.fixture
def user_gen():
    return DummyGenerator(DEFAULT_SCHEMAS['user'])


# --- generate_one ---

def test_generate_one_returns_dict(employee_gen):
    assert isinstance(employee_gen.generate_one(), dict)


def test_generate_one_employee_fields(employee_gen):
    result = employee_gen.generate_one()
    assert 'name' in result
    assert 'department' in result
    assert 'level' in result


def test_generate_one_user_fields(user_gen):
    result = user_gen.generate_one()
    assert 'username' in result
    assert 'email' in result
    assert 'age' in result


def test_generate_one_simple_fields():
    gen = DummyGenerator(DEFAULT_SCHEMAS['simple'])
    result = gen.generate_one()
    assert 'title' in result
    assert 'value' in result


# --- generate_batch ---

def test_generate_batch_count(employee_gen):
    assert len(employee_gen.generate_batch(5)) == 5


def test_generate_batch_zero(employee_gen):
    assert employee_gen.generate_batch(0) == []


def test_generate_batch_all_dicts(employee_gen):
    assert all(isinstance(item, dict) for item in employee_gen.generate_batch(3))


def test_generate_batch_each_has_required_fields(employee_gen):
    for item in employee_gen.generate_batch(5):
        assert 'name' in item
        assert 'department' in item
        assert 'level' in item


# --- 필드 타입별 값 검증 ---

def test_age_is_numeric_string():
    gen = DummyGenerator([FieldDef('age', 'age')])
    for _ in range(20):
        result = gen.generate_one()
        assert result['age'].isdigit()
        assert 20 <= int(result['age']) <= 60


def test_level_valid_values():
    gen = DummyGenerator([FieldDef('level', 'level')])
    valid = {'Junior', 'Mid', 'Senior'}
    for _ in range(20):
        assert gen.generate_one()['level'] in valid


def test_email_contains_at():
    gen = DummyGenerator([FieldDef('email', 'email')])
    for _ in range(10):
        assert '@' in gen.generate_one()['email']


def test_phone_format():
    gen = DummyGenerator([FieldDef('phone', 'phone')])
    for _ in range(10):
        phone = gen.generate_one()['phone']
        assert phone.startswith('010-')
        parts = phone.split('-')
        assert len(parts) == 3
        assert all(p.isdigit() for p in parts[1:])


def test_string_type_length():
    gen = DummyGenerator([FieldDef('title', 'string')])
    for _ in range(10):
        assert len(gen.generate_one()['title']) == 8


def test_int_type_range():
    gen = DummyGenerator([FieldDef('value', 'int')])
    for _ in range(20):
        v = int(gen.generate_one()['value'])
        assert 1 <= v <= 1000


def test_name_has_space():
    gen = DummyGenerator([FieldDef('name', 'name')])
    for _ in range(10):
        assert ' ' in gen.generate_one()['name']


def test_department_valid_values():
    gen = DummyGenerator([FieldDef('department', 'department')])
    valid = {'Engineering', 'Design', 'Product', 'Marketing', 'Sales', 'HR', 'Finance', 'Legal'}
    for _ in range(20):
        assert gen.generate_one()['department'] in valid


# --- 모든 기본 스키마 ---

def test_all_default_schemas_generate_correctly():
    for schema_name, schema in DEFAULT_SCHEMAS.items():
        gen = DummyGenerator(schema)
        result = gen.generate_one()
        for field in schema:
            assert field.name in result, f'{schema_name}: {field.name} 필드 누락'
