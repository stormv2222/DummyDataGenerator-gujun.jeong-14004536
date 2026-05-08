from datetime import datetime

from app.watcher import FileWatcher
from generator.engine import DummyGenerator
from generator.schema import DEFAULT_SCHEMAS
from models.record import RecordRepository
from views.monitor_view import MonitorView


class DummyController:
    def __init__(self, repo: RecordRepository, view: MonitorView, watcher: FileWatcher):
        self._repo = repo
        self._view = view
        self._watcher = watcher
        self._watcher._callback = self._on_file_changed

    def _on_file_changed(self) -> None:
        self._do_refresh()

    def _do_refresh(self) -> None:
        records = self._repo.read_all()
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self._view.show_dashboard(records, now)

    def auto_generate_and_insert(self) -> None:
        schema_keys = list(DEFAULT_SCHEMAS.keys())
        schema_name = self._view.get_input(f'스키마 선택 ({"/".join(schema_keys)}): ')
        if schema_name not in DEFAULT_SCHEMAS:
            self._view.show_message(f'알 수 없는 스키마입니다: {schema_name}')
            return
        count_str = self._view.get_input('생성 건수: ')
        try:
            count = int(count_str)
            if count <= 0:
                raise ValueError
        except ValueError:
            self._view.show_message('올바른 건수를 입력하세요. (1 이상 정수)')
            return
        gen = DummyGenerator(DEFAULT_SCHEMAS[schema_name])
        for fields in gen.generate_batch(count):
            self._repo.create(fields)
        self._view.show_message(f'{count}건을 자동 생성해 삽입했습니다.')
        self._do_refresh()

    def manual_insert(self) -> None:
        schema_keys = list(DEFAULT_SCHEMAS.keys())
        schema_name = self._view.get_input(f'스키마 선택 ({"/".join(schema_keys)}): ')
        if schema_name not in DEFAULT_SCHEMAS:
            self._view.show_message(f'알 수 없는 스키마입니다: {schema_name}')
            return
        fields = {}
        for field_def in DEFAULT_SCHEMAS[schema_name]:
            fields[field_def.name] = self._view.get_input(f'  {field_def.name}: ')
        record = self._repo.create(fields)
        self._view.show_message(f'1건을 삽입했습니다. [ID: {record.id}]')
        self._do_refresh()

    def clear_all(self) -> None:
        records = self._repo.read_all()
        if not records:
            self._view.show_message('삭제할 데이터가 없습니다.')
            return
        confirm = self._view.get_input(f'전체 {len(records)}건을 삭제합니다. 계속하시겠습니까? (y/n): ')
        if confirm.lower() != 'y':
            self._view.show_message('취소했습니다.')
            return
        for record in records:
            self._repo.delete(record.id)
        self._view.show_message(f'{len(records)}건을 삭제했습니다.')
        self._do_refresh()

    def search_records(self) -> None:
        key = self._view.get_input('검색할 필드명: ')
        value = self._view.get_input('검색할 값: ')
        results = self._repo.search(key, value)
        if not results:
            self._view.show_message('검색 결과가 없습니다.')
            return
        self._view.show_message(f'{len(results)}건 검색되었습니다.')
        for r in results:
            self._view.show_record(r)

    def run(self) -> None:
        self._watcher.start()
        try:
            self._do_refresh()
            while True:
                cmd = self._view.get_input('> ')
                if cmd == 'q':
                    self._view.show_message('종료합니다.')
                    break
                elif cmd == 'a':
                    self.auto_generate_and_insert()
                elif cmd == 'm':
                    self.manual_insert()
                elif cmd == 'c':
                    self.clear_all()
                elif cmd == 's':
                    self.search_records()
                else:
                    self._view.show_message('올바른 명령어를 입력하세요. (a/m/c/s/q)')
        finally:
            self._watcher.stop()
