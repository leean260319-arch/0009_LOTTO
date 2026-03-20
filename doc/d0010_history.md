# d0010_history.md - 변경 이력

## 문서 이력
| 버전 | 날짜 | 변경 내용 | 작성자 |
|------|------|----------|--------|
| v01 | 2026-02-24 | 초기 작성 | 엔티티 |
| v02 | 2026-03-10 | 전쟁맵 프로젝트 이력 추가 | 엔티티 |
| v03 | 2026-03-13 | 로또분석기 프로젝트 개발 이력 추가 | 엔티티 |
| v04 | 2026-03-13 | exe 데이터 영구 저장소 수정 | 엔티티 |

---

## 변경 이력
| 버전 | 날짜 | 내용 |
|------|------|------|
| v01 | 2026-03-10 | 둠스데이 라스트서바이버 전쟁맵 전략 플랫폼 초기 개발 |
| v01 | 2026-03-10 | - Streamlit + Supabase 기반 웹앱 구축 |
| | | - Fabric.js 캔버스 with 유저 아이콘, 깃발, 드로잉 도구 |
| | | - bcrypt 인증 시스템 |
| | | - 관리자 계정 관리 (마스터_admin: endvise) |
| | | - 실시간 동기화 및 사용자 Presence 추적 |
| | | - Streamlit Cloud 배포 완료 |
| v03 | 2026-03-13 | 로또번호 당첨번호 분석기 개발 |
| | | - Tkinter 기반 로컬 데스크톱 GUI |
| | | - 동행복권 API 크롤링 (src/crawler/) |
| | | - SQLite 데이터 저장 (src/storage/) |
| | | - 출현빈도 분석 (src/analyzer/) |
| | | - 통계 기반 번호 추천 (src/recommender/) |
| | | - Matplotlib 시각화 (Tkinter Canvas 연동) |
| | | - PyInstaller exe 빌드 (53.5 MB) |
| v04 | 2026-03-13 | exe 데이터 영구 저장소 수정 |
| | | - db.py 수정: exe 실행 시 %APPDATA%\LottoAnalyzer\ 사용 |
| | | - 데이터가每次실행마다 삭제되는 문제 해결 |

---

## 빌드 상세
| 날짜 | 버전 | 결과 | 파일 크기 | 비고 |
|------|------|------|---------|------|
| 2026-03-13 | v03 | 성공 | 53.5 MB | dist/lotto-analyzer.exe |

---

## 주요 아키텍처 결정 사항
| 날짜 | 결정 | 이유 |
|------|------|------|
| 2026-03-10 | Streamlit 프레임워크 선택 | 기존 Android自动化 프로젝트와 다른 웹앱 필요, 빠른 개발 가능 |
| 2026-03-10 | Supabase 선택 | PostgreSQL + Realtime 기능, 무료 티어 충족, 손쉬운 설정 |
| 2026-03-10 | Fabric.js 캔버스 | Canvas API 기반, 다양한 드로잉 도구 지원, React 없이 사용 가능 |
| 2026-03-10 | bcrypt 인증 | Django/Flask와 유사한 보안 레벨, Python 기본 지원 |
| 2026-03-13 | Tkinter GUI | Python 내장 라이브러리, 별도 설치 불필요, 가벼운 exe 가능 |
| 2026-03-13 | SQLite | 단일 파일 DB, 별도 서버 불필요, 간단한 CRUD |
| 2026-03-13 | PyInstaller | 가장 성숙한 Python exe 빌드 도구 |

---

## 개발 상세 내용

### v03 (2026-03-13) - 로또분석기

**프로젝트 구조:**
```
lotto-analyzer/
├── src/
│   ├── crawler/
│   │   ├── __init__.py
│   │   └── lotto_crawler.py      # 동행복권 API 크롤러
│   ├── analyzer/
│   │   ├── __init__.py
│   │   └── frequency.py           # 출현빈도 분석
│   ├── storage/
│   │   ├── __init__.py
│   │   └── db.py                 # SQLite 저장소
│   ├── recommender/
│   │   ├── __init__.py
│   │   └── number_recommender.py # 번호 추천
│   └── gui/
│       ├── __init__.py
│       └── main.py               # Tkinter GUI
├── data/output/                   # SQLite DB 저장 (소스 실행 시)
├── tests/
│   └── test_lotto.py
├── pyproject.toml
├── main.py
├── build_exe.py
└── README.md
```

**주요 기능:**
1. 데이터 크롤링 - 동행복권 API 호출
2. SQLite 저장 - 중복 체크, CRUD
3. 출현빈도 분석 - 회차별 필터링
4. 번호 추천 - 상위/하위/혼합/무작위
5. Matplotlib 시각화 - Tkinter Canvas 연동
6. exe 빌드 - PyInstaller 단일 파일

---

## 문서 종료
