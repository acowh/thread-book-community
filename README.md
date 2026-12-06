# ThRead · 도서 커뮤니티와 임베딩 추천

SSAFY AI Core 관통 과제 `pjt_10`를 포트폴리오에 기록하기 위한 로컬 작업본입니다.

## 개요와 문제 정의

도서와 독서 기록의 상호작용을 페이지 전체 새로고침 없이 처리하고, 이미 계산된 임베딩을 활용해 추천 요청 비용을 줄입니다.

## 주요 기능과 시스템 구조

도서 메타데이터 → 사전 임베딩 → 정규화 벡터 저장 → 선택 도서와 내적 → 상위 3권 → AJAX UI와 Django 상세

- **기술 스택** — Python, Django, JavaScript, axios, SQLite, OpenAI Embeddings
- **핵심 알고리즘과 데이터 처리** — 원본에서 단위벡터 내적은 코사인 유사도입니다. 자기 자신은 제외하고 상위 3건을 고릅니다. 디스크의 임베딩은 프로세스 내 캐시를 사용합니다. 합성 재현은 로컬 정규화와 입력 검사도 별도로 보여줍니다.
- **코드 구성** — app/ (Django·AJAX·추천 사본), src/thread_book_community/ (독립 재현), tests/, docs/

## 설치·실행·테스트

독립 재현 예제는 Python 3.11.17 기준이고 외부 패키지 설치나 유료 모델 호출이 필요하지 않습니다. 이 README의 디렉터리에서 실행합니다.

```sh
PYTHONPATH=src python -m thread_book_community.demo
PYTHONPATH=src python -m unittest discover -s tests -v
```

## 원본 앱 사본

- `app/requirements.txt`는 과제 앱의 기존 의존성 명세입니다. `requirements-offline.txt`는 이번 검증 환경에서 사용한 의존성입니다. 기존 앱과 독립 예제는 서로 다른 실행 경로입니다.
- `.env.example`에는 선택적 설정 이름과 빈 인증값만 있습니다. 시험 시 실제 자격증명은 필요하지 않습니다.
- 다음 명령은 로컬 앱 진입점입니다. AI 요청 검증에는 아래 Mock 테스트나 합성 실행을 사용합니다.

```sh
python -m pip install -r requirements-offline.txt
python app/test_offline_app.py
```

```sh
cd app
python manage.py migrate
python manage.py seed_synthetic_books
python manage.py runserver
```

## 기술적 문제 해결과 본인 기여

임베딩 생성을 매 요청 경로에서 분리했습니다. 이번 사본은 이미지 생성 SDK도 해당 요청에서만 가져오게 해, 네트워크 없이 추천과 도서 목록을 검증할 수 있게 했습니다.

팀으로 수행한 프로젝트에서 작성·재사용 범위를 확인받은 Django·AJAX·추천 코드를 옮겼습니다. 공개 소개에서는 기능 구현과 협업 과정에서 맡은 결정의 근거를 함께 연결할 수 있습니다.

## 검증 결과

- **원본 문서 및 앱 기록** — 원본 README는 AJAX 기능과 추천 알고리즘 실행을 기술합니다. 기존 기본 tests.py에는 실행 대상 테스트 케이스가 없어, 원본 추천 함수와 합성 DB 목록을 검증하는 Django 테스트 2개를 추가했습니다.
- **이번 로컬 검증** — Python 3.11.17에서 합성 실행과 독립 재현 테스트 4개 통과, 별도의 앱 테스트 2개 통과. 실제 외부 API·LLM과 실제 사용자 데이터는 사용하지 않았습니다.

## 한계와 개선 방향

원본 도서 데이터, 표지, 회원 DB 및 임베딩은 복제하지 않았습니다. 오프라인 추천 순위 검증이 실제 도서 추천 정확도를 나타내지 않습니다.

다음 단계는 기존 /projects/thread-book-community를 갱신할 때 원본 방식과 합성 검증을 구분해 반영입니다.
