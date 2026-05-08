from dataclasses import dataclass
from typing import Literal

FieldType = Literal['name', 'age', 'email', 'department', 'level', 'phone', 'string', 'int']


@dataclass
class FieldDef:
    name: str
    field_type: FieldType


DEFAULT_SCHEMAS: dict[str, list[FieldDef]] = {
    'employee': [
        FieldDef('name', 'name'),
        FieldDef('department', 'department'),
        FieldDef('level', 'level'),
    ],
    'user': [
        FieldDef('username', 'name'),
        FieldDef('email', 'email'),
        FieldDef('age', 'age'),
    ],
    'simple': [
        FieldDef('title', 'string'),
        FieldDef('value', 'int'),
    ],
}
