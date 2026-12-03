# Project Execution Roadmap

## Phase 1: Core Backend & Data Infrastructure (완료)
* **목표**: Mini PC Docker 환경 셋업, DB 스키마 배포, 핵심 REST API 구축.
* **세부 작업**:
  - [x] 1. PostgreSQL (pgvector 포함) Docker Compose 환경 구성.
  - [x] 2. SQLAlchemy 2.0 기반 비동기 스키마 정의 (`users`, `posts`, `post_images`, `tags`).
  - [x] 3. JWT 인증 및 회원/로그인 엔드포인트.
  - [x] 4. 게시물 CRUD 엔드포인트 (`visibility` 필터링 포함).
  - [x] 5. 이미지 업로드/서빙 파이프라인 (2MB 제한 및 로컬 볼륨 마운트).
* **결과물**: Swagger/OpenAPI를 통해 검증 가능한 백엔드 컨테이너.

## Phase 2: Android Native Application
* **목표**: 모바일 환경에서 직관적인 라이프로그 기록 및 타임라인 카드 뷰 완성.
* **세부 작업**:
  - [ ] 1. Jetpack Compose 기반 타임라인 카드 UI (기록이 있는 날짜만 렌더링).
  - [ ] 2. 날짜 선택기(DatePicker) 및 일기 작성/편집 뷰.
  - [ ] 3. 단말 내 이미지 리사이징 & WebP 압축 파이프라인 (최대 2MB).
  - [ ] 4. Retrofit/Ktor 기반 백엔드 API 연동 및 로컬 Room 캐싱.
* **결과물**: 안드로이드 실기기 디버그 빌드 (APK).

## Phase 3: Public Web Blog & Production Exposure
* **목표**: 도메인 할당 및 외부 방문자를 위한 읽기 전용 공개 블로그 서빙.
* **세부 작업**:
  - [ ] 1. React/Vite 기반 공개 블로그 웹 뷰 구현 (방문자용 타임라인/태그 필터).
  - [ ] 2. Cloudflare Tunnel (cloudflared) 컨테이너 설정 및 개인 도메인 연결.
  - [ ] 3. Cloudflare Edge Caching 적용 (공개 읽기 요청에 대한 Mini PC 부하 최소화).
* **결과물**: 외부 인터넷에서 접속 가능한 공개 HTTPS 웹 블로그.

## Phase 4: Future Plan (AI Semantic Search)
* **목표**: 자연어 질의를 통한 개인 기억 검색 ("작년에 가족들과 게 잡으러 갔던 날 알려줘").
* **세부 작업**:
  - [ ] 1. 일기 저장 시 외부 AI API(OpenAI/Anthropic)를 통한 텍스트 임베딩 생성.
  - [ ] 2. pgvector 기반 코사인 유사도 검색 엔드포인트 구축.
  - [ ] 3. RAG 기반 질의응답 인터페이스 (앱/웹 공통 적용).