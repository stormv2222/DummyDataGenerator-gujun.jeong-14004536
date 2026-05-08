# DummyDataGenerator

테스트용 Dummy Data를 자동 생성하여 JSON 파일 기반 DB에 삽입하고,
생성된 데이터를 콘솔에서 실시간으로 조회·모니터링하는 POC 도구.

---

## 요구사항

- Python 3.11 이상
- 외부 패키지 없음 (표준 라이브러리만 사용)
- 테스트 실행 시 pytest 필요

```bash
pip install pytest
```

---

## 실행

```bash
python main.py
```

`data/records.json`이 없으면 자동으로 생성된다.

---

## 화면 예시

```
=== DummyDataGenerator === [갱신: 2026-05-08 10:30:00]
총 레코드: 5건  |  필드: name, department, level

  [ID: 1]  name=Alice Smith  department=Engineering  level=Senior
  [ID: 2]  name=Bob Jung     department=Design       level=Mid
  [ID: 3]  name=Carol Lee    department=Product      level=Junior
  [ID: 4]  name=Dave Kim     department=HR           level=Senior
  [ID: 5]  name=Eve Park     department=Finance      level=Mid

명령어: (a)자동생성  (m)수동입력  (c)전체삭제  (s)검색  (q)종료
>
```

파일이 외부에서 변경되면 1초 이내에 화면이 자동 갱신된다.

---

## 명령어

| 키 | 동작 |
|---|---|
| `a` | 스키마·건수 선택 → 모든 필드값을 랜덤으로 자동 생성·삽입 |
| `m` | 스키마 선택 후 각 필드값을 직접 입력 → 1건 삽입 |
| `c` | 전체 레코드 삭제 (y/n 확인 후 실행) |
| `s` | 필드명·값으로 레코드 검색 |
| `q` | 종료 |

### `a` 자동생성 흐름

```
스키마 선택 (employee/user/simple): employee
생성 건수: 10
10건을 자동 생성해 삽입했습니다.
```

### `m` 수동입력 흐름

```
스키마 선택 (employee/user/simple): employee
  name: Alice
  department: Engineering
  level: Senior
1건을 삽입했습니다. [ID: 6]
```

---

## 기본 제공 스키마

| 스키마 | 필드 |
|---|---|
| `employee` | name, department, level |
| `user` | username, email, age |
| `simple` | title, value |

---

## 데이터 파일 구조

`data/records.json`

```json
{
  "next_id": 3,
  "records": [
    { "id": 1, "name": "Alice Smith", "department": "Engineering", "level": "Senior" },
    { "id": 2, "name": "Bob Jung",    "department": "Design",      "level": "Mid" }
  ]
}
```

---

## 프로젝트 구조

```
DummyDataGenerator/
├── json_lib/                   # 커스텀 JSON 파서 (외부 json 모듈 미사용)
├── generator/
│   ├── schema.py               # 필드 타입 정의 및 기본 스키마 3종
│   └── engine.py               # DummyGenerator: 스키마 기반 랜덤 데이터 생성
├── app/
│   └── watcher.py              # FileWatcher: 1초 폴링 파일 변경 감지
├── models/
│   └── record.py               # Record dataclass + RecordRepository (CRUD 전체)
├── views/
│   └── monitor_view.py         # MonitorView: 출력 전담
├── controllers/
│   └── dummy_controller.py     # DummyController: 생성·삽입·삭제·검색 흐름 조율
├── tests/                      # pytest 테스트 (69개)
├── data/
│   └── records.json            # 데이터 저장 파일
└── main.py                     # 실행 진입점
```

---

## 테스트

```bash
# 전체 테스트 실행
python -m pytest tests/ -v

# 레이어별 단독 실행
python -m pytest tests/test_model.py      -v
python -m pytest tests/test_generator.py  -v
python -m pytest tests/test_view.py       -v
python -m pytest tests/test_controller.py -v
```

총 **69개** 테스트가 전부 통과한다.

| 테스트 파일 | 건수 | 검증 대상 |
|---|---|---|
| `test_model.py` | 17 | RecordRepository CRUD 6개 메서드, 영속성 |
| `test_generator.py` | 17 | 필드 타입별 값 형식, 배치 생성, 전체 스키마 |
| `test_view.py` | 12 | 대시보드 출력, 메뉴 문구, 입력 처리 |
| `test_controller.py` | 23 | 자동생성·수동입력·삭제·검색 흐름, 예외 처리 |

---

## 아키텍처

MVC 의존성 방향: `main.py` → `Controller` → (`Model`, `View`)

- **Model** (`models/record.py`): CRUD 전체를 담당하는 단일 `RecordRepository`. JSON I/O는 `json_lib`만 사용.
- **View** (`views/monitor_view.py`): 출력 전담. 비즈니스 로직 없음.
- **Controller** (`controllers/dummy_controller.py`): 랜덤 자동생성(`a`)과 수동입력(`m`)을 분리하여 처리. `FileWatcher` 콜백으로 파일 변경 시 대시보드 자동 갱신.
- **인프라** (`app/watcher.py`): `os.path.getmtime()` 1초 폴링 백그라운드 스레드. MVC 외부 컴포넌트.
