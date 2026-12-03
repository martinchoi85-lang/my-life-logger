## 2026-12-03 - Phase 1 Core Backend & Project Customizations

### Completed
- **인프라 및 Git 초기화**:
  - Git 저장소 초기화 및 `.gitignore`, `.env.example`, `docker-compose.yml` (`pgvector/pgvector:pg16` + FastAPI `backend`) 구성.
  - `backend/docker/init-db.sql`, `backend/Dockerfile`, `backend/requirements.txt` 작성.
- **DB 마이그레이션 & Core 계층**:
  - Alembic 비동기 설정 및 초기 스키마 마이그레이션(`backend/alembic/versions/0001_initial_schema.py`: `users`, `posts`, `post_images`, `tags`, `post_tags`).
  - `backend/app/core/`: 환경 설정(`config.py`), 비동기 세션(`database.py`), `PyJWT` 및 `asyncio.to_thread` 기반 `bcrypt` 인증(`security.py`).
- **모델 / 스키마 / Repository / Service / API v1**:
  - 모든 리소스(`posts`, `post_images`, `tags`)에 `user_id` 멀티테넌시 격리 및 SQLAlchemy 2.0 `Mapped[]` 적용.
  - Repository 패턴(`UserRepository`, `PostRepository`, `FileStorageRepository`) 추상화 및 비동기 구현(`aiofiles` 로컬 스토리지).
  - `AuthService`, `PostService`(`#tag` 한글/영문 자동 파싱), `ImageService`(2MB 제한 `413`, MIME + 매직 바이트 검증 `415`, `PRIVATE`/`PUBLIC` 접근 제어).
  - `/health` 및 `/api/v1/{auth, posts, public, images}` 엔드포인트 구축.
- **Antigravity 프로젝트 커스터마이징**:
  - `code_guide_rail.md`를 `.agents/rules/code_guide_rail.md`로 이동하고 `model_decision` YAML frontmatter 적용.
  - 프로젝트 상시 규칙 `GEMINI.md` 생성 및 `.agents/skills/session-wrap-up/SKILL.md` 추가.

### Key Decisions / Notes
- `passlib`은 Python 3.12 + `bcrypt>=4.1` 호환성 문제로 사용하지 않고 `bcrypt`를 `asyncio.to_thread`로 래핑하여 논블로킹 처리.
- JWT 처리는 `PyJWT` 채택.
- 이미지 접근 제어 시 `PRIVATE` 게시물의 첨부 이미지는 소유자 외 요청(비인증 및 타 사용자)에 대해 `404`를 반환해 리소스 존재 여부 노출 방지.

### Verification
- `docker compose up -d --build`: `life-logger-db-1` (`healthy`), `life-logger-backend-1` (`Up`) 기동 확인.
- PostgreSQL `pgvector` 확장 확인 (`SELECT extname FROM pg_extension WHERE extname = 'vector';` → `vector`).
- `docker compose exec -T backend alembic upgrade head` → `0001_initial_schema` 적용 완료.
- `docker compose exec -T -e BACKEND_URL=http://127.0.0.1:8000 backend pytest -v tests/test_api_e2e.py` → `1 passed in 1.82s`.

