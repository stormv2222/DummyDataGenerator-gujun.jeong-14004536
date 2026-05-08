import random
import string

from generator.schema import FieldDef

_FIRST_NAMES = ['Alice', 'Bob', 'Carol', 'Dave', 'Eve', 'Frank', 'Grace', 'Henry', 'Iris', 'Jack']
_LAST_NAMES  = ['Kim', 'Lee', 'Park', 'Choi', 'Jung', 'Smith', 'Johnson', 'Williams', 'Brown', 'Jones']
_DEPARTMENTS = ['Engineering', 'Design', 'Product', 'Marketing', 'Sales', 'HR', 'Finance', 'Legal']
_LEVELS      = ['Junior', 'Mid', 'Senior']
_DOMAINS     = ['gmail.com', 'yahoo.com', 'outlook.com', 'company.com', 'example.com']


class DummyGenerator:
    def __init__(self, schema: list[FieldDef]):
        self._schema = schema

    def generate_one(self) -> dict:
        return {field.name: self._generate_value(field.field_type) for field in self._schema}

    def generate_batch(self, count: int) -> list[dict]:
        return [self.generate_one() for _ in range(count)]

    def _generate_value(self, field_type: str) -> str:
        if field_type == 'name':
            return f'{random.choice(_FIRST_NAMES)} {random.choice(_LAST_NAMES)}'
        if field_type == 'age':
            return str(random.randint(20, 60))
        if field_type == 'email':
            username = ''.join(random.choices(string.ascii_lowercase, k=6))
            return f'{username}@{random.choice(_DOMAINS)}'
        if field_type == 'department':
            return random.choice(_DEPARTMENTS)
        if field_type == 'level':
            return random.choice(_LEVELS)
        if field_type == 'phone':
            return f'010-{random.randint(1000, 9999)}-{random.randint(1000, 9999)}'
        if field_type == 'string':
            return ''.join(random.choices(string.ascii_letters, k=8))
        if field_type == 'int':
            return str(random.randint(1, 1000))
        return ''
