import os
from dataclasses import dataclass
from typing import Optional

import json_lib


@dataclass
class Record:
    id: int
    fields: dict


class RecordRepository:
    def __init__(self, file_path: str):
        self._file_path = file_path

    def _load_raw(self) -> dict:
        if not os.path.exists(self._file_path):
            return {'next_id': 1, 'records': []}
        raw = json_lib.load(self._file_path)
        if not isinstance(raw, dict) or 'records' not in raw:
            raise ValueError("데이터 파일 형식 오류: 'records' 키를 가진 객체여야 합니다.")
        if not isinstance(raw['records'], list):
            raise ValueError("데이터 파일 형식 오류: 'records' 값은 배열이어야 합니다.")
        return raw

    def _save(self, raw: dict) -> None:
        json_lib.dump(raw, self._file_path, indent=2)

    def _to_record(self, raw: dict) -> Record:
        return Record(
            id=raw['id'],
            fields={k: v for k, v in raw.items() if k != 'id'},
        )

    def create(self, fields: dict) -> Record:
        raw = self._load_raw()
        record_dict = {'id': raw['next_id'], **fields}
        raw['records'].append(record_dict)
        raw['next_id'] += 1
        self._save(raw)
        return self._to_record(record_dict)

    def read_all(self) -> list[Record]:
        return [self._to_record(r) for r in self._load_raw()['records']]

    def read_one(self, record_id: int) -> Optional[Record]:
        for r in self._load_raw()['records']:
            if r['id'] == record_id:
                return self._to_record(r)
        return None

    def update(self, record_id: int, fields: dict) -> Optional[Record]:
        raw = self._load_raw()
        for record in raw['records']:
            if record['id'] == record_id:
                record.update(fields)
                self._save(raw)
                return self._to_record(record)
        return None

    def delete(self, record_id: int) -> bool:
        raw = self._load_raw()
        filtered = [r for r in raw['records'] if r['id'] != record_id]
        if len(filtered) == len(raw['records']):
            return False
        raw['records'] = filtered
        self._save(raw)
        return True

    def search(self, key: str, value: str) -> list[Record]:
        return [
            self._to_record(r) for r in self._load_raw()['records']
            if str(r.get(key, '')) == value
        ]
