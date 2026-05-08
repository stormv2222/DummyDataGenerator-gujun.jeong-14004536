# DummyDataGenerator POC 구현 계획

## 1. 목표

테스트용 Dummy Data를 자동 생성하여 연결된 DB(JSON 파일)에 삽입하고,
생성된 데이터의 상태를 콘솔에서 실시간으로 조회·모니터링할 수 있는 POC 도구를 구현한다.

- **데이터 CRUD 레이어**: [DataPersistence](https://github.com/stormv2222/DataPersistence-gujun.jeong-14004536)의 CRUD 로직을 MVC Model로 흡수
- **데이터 조회·모니터링 레이어**: [DataMonitor](https://github.com/stormv2222/DataMonitor-gujun.jeong-14004536)의 MVC 패턴 및 `FileWatcher` 재사용

---

## 2. 참고 레포 분석

### DataPersistence

| 구성요소 | 역할 | 재사용 방식 |
|---|---|---|
| `json_lib/` | 커스텀 JSON 파서 (lexer → parser → serializer) | 그대로 복사 |
| `app/repository.py` | JSON 파일 기반 CRUD (`create`, `read_all`, `read_one`, `update`, `delete`, `search`) | CRUD 로직을 `models/record.py`의 `RecordRepository`에 흡수 |

**데이터 파일 구조 (`data/records.json`)**

```json
{
  "next_id": 3,
  "records": [
    { "id": 1, "name": "Alice", "age": "30" },
    { "id": 2, "name": "Bob",   "age": "25" }
  ]
}
```

### DataMonitor

| 구성요소 | 역할 | 재사용 방식 |
|---|---|---|
| `models/record.py` | `Record` dataclass + `RecordRepository` (읽기 전용) | CRUD 전체로 확장하여 Model 레이어 단일화 |
| `views/monitor_view.py` | 대시보드 출력 전담 | 그대로 재사용 (메뉴 안내 문구만 수정) |
| `controllers/monitor_controller.py` | 메뉴 루프 + 파일 변경 감지 자동 갱신 | 생성·삭제 기능 추가 후 재사용 |
| `app/watcher.py` | `FileWatcher` — 1초 폴링 파일 변경 감지 | 그대로 복사 |

---

## 3. 아키텍처 설계

### 핵심 변경: Repository → MVC Model 통합

DataPersistence의 `app/repository.py`(CRUD)와 DataMonitor의 `models/record.py`(읽기 전용)를
`models/record.py` 하나로 통합한다.

- `RecordRepository`가 CRUD 전체(`create`, `read_all`, `read_one`, `update`, `delete`, `search`)를 담당
- `app/repository.py`는 사용하지 않음 (역할이 Model로 흡수됨)
- Controller는 `RecordRepository` 하나만 주입받아 생성·삭제·조회 모두 처리

### 의존성 방향

```
main.py  (Wiring)
  ├── RecordRepository    →  models/record.py               [Model: CRUD 전체]
  ├── DummyGenerator      →  generator/engine.py            [Dummy Data 생성 엔진]
  ├── MonitorView         →  views/monitor_view.py          [View: 출력 전담]
  ├── FileWatcher         →  app/watcher.py                 [인프라: 파일 변경 감지]
  └── DummyController     →  controllers/dummy_controller.py [Controller]
          │
          ├── _repo       (RecordRepository)  ← CRUD 전체 (생성·삭제·조회·검색)
          ├── _generator  (DummyGenerator)    ← 스키마 기반 랜덤 데이터 생성
          ├── _view       (MonitorView)       ← 화면 출력
          └── _watcher    (FileWatcher)       ← 파일 변경 시 대시보드 자동 갱신
```

### 레이어별 책임

| 레이어 | 파일 | 책임 |
|---|---|---|
| **Model** | `models/record.py` | `Record` dataclass + `RecordRepository` (CRUD 전체). DataPersistence의 CRUD 로직과 DataMonitor의 읽기 로직을 통합 |
| **생성 엔진** | `generator/engine.py` | 스키마 정의를 읽어 랜덤 Dummy Data를 생성. 외부 라이브러리 없이 `random`, `string` 표준 라이브러리만 사용 |
| **스키마 정의** | `generator/schema.py` | 생성할 데이터의 필드 목록과 타입을 정의. 기본 제공 스키마(`name`, `age`, `email`, `department` 등) |
| **View** | `views/monitor_view.py` | DataMonitor의 `MonitorView` 재사용. 대시보드 출력, 메시지 출력, 입력 수신 |
| **Controller** | `controllers/dummy_controller.py` | Dummy Data 생성·삽입·삭제 흐름 조율. 메뉴 루프 진입점. 파일 변경 시 자동 갱신 |
| **인프라** | `app/watcher.py` | DataMonitor의 `FileWatcher` 그대로 복사. 1초 폴링 백그라운드 스레드 |
| **Wiring** | `main.py` | 레이어 생성 및 의존성 주입 후 `controller.run()` 호출 |

---

## 4. 디렉토리 구조

```
DummyDataGenerator/
├── docs/
│   └── PLAN.md                      # 이 문서
├── data/
│   └── records.json                 # Dummy Data 저장 파일 (자동 생성)
├── json_lib/                        # DataPersistence에서 복사
│   ├── __init__.py
│   ├── lexer.py
│   ├── parser.py
│   └── serializer.py
├── generator/                       # Dummy Data 생성 엔진 (신규)
│   ├── __init__.py
│   ├── schema.py                    # 필드 타입 정의 및 기본 스키마
│   └── engine.py                    # DummyGenerator: 스키마 기반 랜덤 데이터 생성
├── app/                             # 인프라
│   ├── __init__.py
│   └── watcher.py                   # DataMonitor에서 복사 (파일 변경 감지)
├── models/                          # Model 레이어 (CRUD 전체)
│   ├── __init__.py
│   └── record.py                    # Record dataclass + RecordRepository (CRUD 통합, 신규 구현)
├── views/                           # View 레이어
│   ├── __init__.py
│   └── monitor_view.py              # DataMonitor에서 복사 (출력 전담, 메뉴 문구 수정)
├── controllers/                     # Controller 레이어
│   ├── __init__.py
│   └── dummy_controller.py          # 생성·삽입·삭제·모니터링 흐름 조율 (신규)
├── tests/                           # 테스트
│   ├── test_model.py
│   ├── test_generator.py
│   ├── test_view.py
│   └── test_controller.py
└── main.py                          # Wiring 진입점
```

---

## 5. 핵심 시그니처

### Model — `models/record.py`

DataPersistence의 CRUD 로직과 DataMonitor의 `Record` dataclass를 하나로 통합한다.

```python
@dataclass
class Record:
    id: int
    fields: dict          # id를 제외한 동적 필드 (key-value)

class RecordRepository:
    def __init__(self, file_path: str)

    # 쓰기 (DataPersistence의 Repository에서 흡수)
    def create(self, fields: dict) -> Record
    def update(self, record_id: int, fields: dict) -> Record | None
    def delete(self, record_id: int) -> bool

    # 읽기 (DataMonitor의 RecordRepository에서 흡수)
    def read_all(self) -> list[Record]
    def read_one(self, record_id: int) -> Record | None
    def search(self, key: str, value: str) -> list[Record]
```

### 생성 엔진 — `generator/schema.py`

```python
FieldType = Literal['name', 'age', 'email', 'department', 'level', 'phone', 'string', 'int']

@dataclass
class FieldDef:
    name: str
    field_type: FieldType

DEFAULT_SCHEMAS: dict[str, list[FieldDef]] = {
    'employee': [FieldDef('name', 'name'), FieldDef('department', 'department'), FieldDef('level', 'level')],
    'user':     [FieldDef('username', 'name'), FieldDef('email', 'email'), FieldDef('age', 'age')],
    'simple':   [FieldDef('title', 'string'), FieldDef('value', 'int')],
}
```

### 생성 엔진 — `generator/engine.py`

```python
class DummyGenerator:
    def __init__(self, schema: list[FieldDef])
    def generate_one(self) -> dict
    def generate_batch(self, count: int) -> list[dict]
```

### Controller — `controllers/dummy_controller.py`

```python
class DummyController:
    def __init__(self, repo: RecordRepository, generator: DummyGenerator, view: MonitorView, watcher: FileWatcher)
    def auto_generate_and_insert(self) -> None  # 스키마·건수 선택 → 랜덤값으로 N건 자동 생성·삽입 (사용자 입력 없음)
    def manual_insert(self) -> None             # 사용자가 각 필드값을 직접 입력해 1건 삽입
    def clear_all(self) -> None                 # repo.read_all() 후 전체 repo.delete() (y/n 확인)
    def search_records(self) -> None            # repo.search() 결과 view 출력
    def run(self) -> None                       # 메뉴 루프 진입점 (a/m/c/s/q)
```

### Wiring — `main.py`

```python
repo       = RecordRepository('data/records.json')
schema     = DEFAULT_SCHEMAS['employee']
generator  = DummyGenerator(schema)
view       = MonitorView()
watcher    = FileWatcher('data/records.json', callback=None)
controller = DummyController(repo, generator, view, watcher)
controller.run()
```

### 메뉴 구조

```
=== DummyDataGenerator === [갱신: 2026-05-08 10:30:00]
총 레코드: 5건  |  필드: name, department, level

  [ID: 1]  name=Alice  department=Engineering  level=Senior
  ...

명령어: (a)자동생성  (m)수동입력  (c)전체삭제  (s)검색  (q)종료
>
```

| 키 | 동작 |
|---|---|
| `a` | 스키마·건수만 입력하면 나머지 필드값은 모두 랜덤으로 자동 생성·삽입 |
| `m` | 스키마의 각 필드값을 사용자가 직접 입력해 1건 삽입 |
| `c` | 전체 레코드 삭제 (y/n 확인 후 실행) |
| `s` | 필드·값으로 검색 |
| `q` | 종료 |

#### `a` 자동생성 흐름

```
스키마 선택 (employee/user/simple): employee
생성 건수: 20
→ 20건을 랜덤값으로 자동 생성해 삽입합니다. [완료]
```

#### `m` 수동입력 흐름

```
스키마 선택 (employee/user/simple): employee
  name: Alice
  department: Engineering
  level: Senior
→ 1건을 삽입했습니다. [ID: 6]
```

---

## 6. 기술 스택

- **언어**: Python 3.11+
- **외부 의존성**: 없음 (Python 표준 라이브러리만 사용)
  - `random`, `string`: Dummy Data 생성
  - `os`, `time`, `threading`: 파일 감시
  - `dataclasses`, `typing`: 모델 정의
  - `unittest`: 테스트
- **JSON I/O**: `json_lib` (DataPersistence에서 복사)
- **DB**: JSON 파일 (`data/records.json`) — DataPersistence 스키마 호환

---

## 7. 구현 단계 (Phase)

### Phase 1 — 프로젝트 세팅

**작업 목록**
- 디렉토리 골격 생성 (`generator/`, `app/`, `models/`, `views/`, `controllers/`, `data/`, `tests/`)
- `json_lib/` — DataPersistence 레포에서 복사
- `app/watcher.py` — DataMonitor 레포에서 복사
- `views/monitor_view.py` — DataMonitor 레포에서 복사 (메뉴 안내 문구 수정 예정)
- 초기 `data/records.json` 시드 파일 생성 (빈 상태: `{"next_id": 1, "records": []}`)

**완료 기준**: `python -c "import json_lib; import app.watcher"` 오류 없이 실행된다.

---

### Phase 2 — Model (`models/record.py`)

DataPersistence의 CRUD 로직과 DataMonitor의 읽기 로직을 하나의 `RecordRepository`로 통합 구현한다.

**작업 목록**
- `Record` dataclass 구현 (`id: int`, `fields: dict`)
- `RecordRepository` 구현
  - `_load_raw()` / `_save()` — `json_lib` 기반 파일 I/O
  - `_to_record()` — raw dict → `Record` 변환
  - `create(fields)` — DataPersistence의 `create()` 로직 이식
  - `read_all()` / `read_one(id)` / `search(key, value)` — DataMonitor의 읽기 로직 이식
  - `update(id, fields)` / `delete(id)` — DataPersistence의 로직 이식
- `tests/test_model.py` 작성 및 통과

**완료 기준**: `RecordRepository`의 CRUD 6개 메서드가 모두 정상 동작하고, `test_model.py` 전체 통과한다.

---

### Phase 3 — Dummy Data 생성 엔진 (`generator/schema.py`, `generator/engine.py`)

**작업 목록**
- `generator/schema.py`
  - `FieldType` 리터럴 타입 정의
  - `FieldDef` dataclass 정의
  - `DEFAULT_SCHEMAS` 기본 스키마 3종 정의 (`employee`, `user`, `simple`)
- `generator/engine.py`
  - `DummyGenerator` 클래스 구현
  - 필드 타입별 랜덤 값 생성 로직 (표준 라이브러리 `random`, `string`)
    - `name`: 성+이름 조합 (목록에서 선택)
    - `age`: 20~60 범위 정수 문자열
    - `email`: `{username}@{domain}` 형식
    - `department`: 부서명 목록에서 선택
    - `level`: `Junior` / `Mid` / `Senior` 중 선택
    - `phone`: `010-XXXX-XXXX` 형식
    - `string`: 8자리 랜덤 알파벳
    - `int`: 1~1000 범위 정수 문자열
  - `generate_one()` / `generate_batch(count)` 구현
- `tests/test_generator.py` 작성 및 통과

**완료 기준**: `DummyGenerator.generate_batch(5)` 호출 시 스키마에 맞는 필드를 가진 dict 5건을 반환한다.

---

### Phase 4 — Controller (`controllers/dummy_controller.py`) + View 메뉴 문구 수정

**작업 목록**
- `views/monitor_view.py` 메뉴 안내 문구 수정: `(g)생성·삽입  (c)전체삭제  (s)검색  (q)종료`
- `DummyController` 클래스 구현
  - `__init__(repo, generator, view, watcher)` — `RecordRepository` 단일 주입
  - `auto_generate_and_insert()`: 스키마·건수 입력 → `generator.generate_batch(n)` → `repo.create()` N회 반복. 필드값은 모두 랜덤 자동 생성
  - `manual_insert()`: 스키마 선택 → 각 필드명을 안내하며 사용자에게 값 입력 수신 → `repo.create()` 1건 삽입
  - `clear_all()`: `repo.read_all()` 후 y/n 확인 → 전체 `repo.delete()`
  - `search_records()`: `repo.search()` 후 `view` 출력
  - `_on_file_changed()`: `repo.read_all()` 후 `view.show_dashboard()` 재호출
  - `run()`: `watcher.start()` → 메뉴 루프(a/m/c/s/q) → `watcher.stop()`
- `tests/test_controller.py` 작성 및 통과

**완료 기준**: `auto_generate_and_insert()` 호출 시 N건이 자동으로 삽입되고, `manual_insert()` 호출 시 사용자가 입력한 값으로 1건이 삽입된다.

---

### Phase 5 — Wiring 및 통합 (`main.py`)

**작업 목록**
- `main.py` 구현: 레이어 생성 및 의존성 주입
  ```python
  repo       = RecordRepository('data/records.json')
  schema     = DEFAULT_SCHEMAS['employee']
  generator  = DummyGenerator(schema)
  view       = MonitorView()
  watcher    = FileWatcher('data/records.json', callback=None)
  controller = DummyController(repo, generator, view, watcher)
  controller.run()
  ```
- 전체 테스트 스위트 실행 및 통과 확인

**완료 기준**: `python main.py` 실행 → 대시보드 출력 → `g` 생성·삽입 → 자동 갱신 → `s` 검색 → `c` 전체 삭제 → `q` 종료 전체 흐름이 동작한다.

---

## 8. Phase별 검증 시나리오

| Phase | 검증 방법 |
|---|---|
| 1 | `python -c "import json_lib; import app.watcher"` 오류 없음 |
| 2 | `RecordRepository` CRUD 6개 메서드 정상 동작, `test_model.py` 전체 통과 |
| 3 | `DummyGenerator.generate_batch(5)` 호출 시 5건 dict 반환, `test_generator.py` 전체 통과 |
| 4 | `generate_and_insert()` 후 `data/records.json`에 레코드 추가 확인, `test_controller.py` 전체 통과 |
| 5 | 전체 흐름: 실행 → 생성·삽입 → 자동 갱신 → 검색 → 전체 삭제 → 종료 확인 |

---

## 9. 재사용 vs 신규 구현 요약

| 파일 | 출처 | 처리 방식 |
|---|---|---|
| `json_lib/` | DataPersistence | 그대로 복사 |
| `app/watcher.py` | DataMonitor | 그대로 복사 |
| `views/monitor_view.py` | DataMonitor | 복사 후 메뉴 안내 문구만 수정 |
| `models/record.py` | DataPersistence + DataMonitor 통합 | **신규 구현** (CRUD 전체 통합) |
| `generator/schema.py` | — | **신규 구현** |
| `generator/engine.py` | — | **신규 구현** |
| `controllers/dummy_controller.py` | DataMonitor 참고 | **신규 구현** (생성·삭제 기능 추가, 단일 repo 주입) |
| `main.py` | DataMonitor 참고 | **신규 구현** |

---

## 10. POC 범위 외 항목

POC이므로 아래 항목은 구현하지 않는다.

- 실제 RDBMS / NoSQL 연결 (SQLite, PostgreSQL, MongoDB 등)
- 네트워크 기반 원격 모니터링
- 다중 파일 동시 감시
- 생성 스키마 파일 외부 설정 (YAML/JSON 설정 파일)
- 페이지네이션
- 인증·권한 처리
- 변경 이력 저장
