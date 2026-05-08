# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 프로젝트 개요

테스트용 Dummy Data를 자동 생성하여 JSON 파일 기반 DB에 삽입하고, 생성된 데이터를 콘솔에서 실시간 모니터링하는 POC 도구.

상세 구현 계획은 `docs/PLAN.md`를 참고한다.

## 실행

```bash
python main.py
```

`data/records.json`이 없으면 자동 생성된다.

## 테스트

```bash
# 전체 테스트
python -m unittest discover -s tests -v

# 레이어별 단독 실행
python -m unittest tests.test_model      -v
python -m unittest tests.test_generator  -v
python -m unittest tests.test_view       -v
python -m unittest tests.test_controller -v
```

## 아키텍처

MVC 의존성 방향: `main.py` → `Controller` → (`Model`, `View`)

```
main.py  (Wiring)
  ├── RecordRepository  →  models/record.py               [Model: CRUD 전체]
  ├── DummyGenerator    →  generator/engine.py            [Dummy Data 생성 엔진]
  ├── MonitorView       →  views/monitor_view.py          [View: 출력 전담]
  ├── FileWatcher       →  app/watcher.py                 [인프라: 파일 변경 감지]
  └── DummyController   →  controllers/dummy_controller.py [Controller]
```

### 레이어별 책임

- **Model** (`models/record.py`): `Record` dataclass + `RecordRepository`. DataPersistence의 CRUD 로직(create/update/delete)과 DataMonitor의 읽기 로직(read_all/read_one/search)을 하나로 통합. `json_lib` 기반 파일 I/O.
- **생성 엔진** (`generator/`): `schema.py`에서 필드 타입과 기본 스키마 3종(`employee`, `user`, `simple`)을 정의. `engine.py`의 `DummyGenerator`가 스키마를 받아 랜덤값 dict를 생성.
- **View** (`views/monitor_view.py`): 출력만 담당. 비즈니스 로직 없음.
- **Controller** (`controllers/dummy_controller.py`): `auto_generate_and_insert()`(랜덤 N건 자동 생성)와 `manual_insert()`(사용자 직접 입력 1건)를 분리. `FileWatcher` 콜백으로 파일 변경 시 대시보드 자동 갱신.
- **인프라** (`app/watcher.py`): `os.path.getmtime()` 1초 폴링 백그라운드 스레드. MVC 외부 컴포넌트로 Controller에 주입.

### 메뉴 구조

| 키 | 동작 |
|---|---|
| `a` | 스키마·건수 선택 → 모든 필드값 랜덤 자동 생성·삽입 |
| `m` | 스키마 선택 → 각 필드값 직접 입력 → 1건 삽입 |
| `c` | 전체 레코드 삭제 (y/n 확인) |
| `s` | 필드·값으로 검색 |
| `q` | 종료 |

## 설계 제약

- **외부 패키지 금지**: `os`, `time`, `threading`, `random`, `string`, `dataclasses`, `typing`, `unittest` 등 표준 라이브러리만 사용.
- **JSON I/O는 반드시 `json_lib`**: 표준 `json` 모듈 대신 `import json_lib`를 사용.
- **`json_lib/` 수정 금지**: DataPersistence 레포에서 복사한 완성 코드. 수정이 필요하면 상위 레이어에서 해결.
- **데이터 파일 스키마**: `{"next_id": int, "records": [{id, ...fields}]}` 구조.
- **View는 출력 전담**: 조건 분기나 데이터 가공은 Controller에서 완료 후 View에 전달.

## 참고 레포

- **DataPersistence** (`app/repository.py` CRUD 로직 참고): `models/record.py`의 `RecordRepository`에 흡수
- **DataMonitor** (MVC 구조 및 FileWatcher 참고): `app/watcher.py`, `views/monitor_view.py` 복사
