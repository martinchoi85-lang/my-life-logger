---
trigger: model_decision
description: Always consult and adhere to these guidelines when planning, creating, modifying, or refactoring code across backend, android, and web components in the LifeLog project.
---

# Antigravity IDE Code Guide Rail

## 1. General Principles
* **No Direct Implementation Without Approval**: 사용자의 명시적인 코드 작성 지시가 있기 전에는 아키텍처 리뷰 및 계획만 수립한다.
* **Repository Pattern Mandate**: 비즈니스 로직(Service)은 데이터 영속성 계층(DB, 로컬 파일시스템, S3)에 직접 의존하지 않고 추상 인터페이스를 통해 접근한다.
* **Multi-Tenancy Guard**: 모든 테이블 스키마, 쿼리, DTO는 초기 단계부터 `user_id`를 필수 식별자로 포함한다.

## 2. Backend (FastAPI / Python)
* **Framework**: FastAPI with Pydantic V2 and SQLAlchemy 2.0 (Async).
* **Data Typing**: 엄격한 Type Hinting 적용 (`typing` 모듈 활용).
* **File Structure**:
  ```text
  backend/
  ├── app/
  │   ├── api/v1/          # Endpoints (auth, posts, public)
  │   ├── core/            # Config, security, database session
  │   ├── models/          # SQLAlchemy DB models
  │   ├── schemas/         # Pydantic request/response schemas
  │   ├── repositories/    # Data access abstraction
  │   └── services/        # Business logic
  ```
* **Performance & Safety**:
  * Mini PC 리소스 보호를 위해 블로킹 I/O 작업 금지 (비동기 처리).
  * 파일 업로드 시 Content-Length 및 MIME-Type 검증 (최대 2MB).

## 3. Android (Kotlin / Jetpack Compose)
* **Architecture**: MVI 또는 MVVM with Clean Architecture.
* **UI**: 100% Jetpack Compose (XML 레이아웃 사용 금지).
* **Offline-First Cache**:
  * Room DB는 Network Data의 캐시 저장소로 동작.
  * 단말 내 WebP 압축 유틸리티(`ImageCompressor`)를 거친 데이터만 업로드 파이프라인으로 진입.

## 4. Web (React / TypeScript / Tailwind)
* **Framework**: Vite + React + TypeScript + Tailwind CSS.
* **Public View Rule**:
  * 인증 토큰이 없는 상태에서는 `PUBLIC` 엔드포인트만 호출.
  * 카드 뷰는 무한 스크롤 또는 월별 가상화 리스트(Virtual List)로 렌더링 성능 최적화.

## 5. Security & Environment
* 하드코딩된 Secret Key, DB 접속 문자열 절대 금지 (`.env` 주입 필수).
* CORS 정책: 모바일 앱 통신 및 설정된 Cloudflare 공용 도메인만 허용.

