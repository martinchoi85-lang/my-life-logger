# Architectural Decision Records (ADR)

## ADR-001: Centralized DB with Visibility Flag vs Local Partitioning
* **Status**: Accepted
* **Context**: 안드로이드 단말 내부 저장소에 비공개 글을 격리하고 공개 글만 서버 DB로 분리 저장하는 방안 검토.
* **Decision**: 모든 글을 중앙 PostgreSQL 인스턴스에 저장하고 `visibility` (`PRIVATE` | `PUBLIC`) 컬럼으로 접근 권한을 제어한다.
* **Consequence**:
  * 양방향 오프라인 동기화/충돌 해결 복잡도(Sync Complexity)를 사전에 제거함.
  * 추후 전체 일기를 대상으로 한 AI 벡터 검색 확장이 즉시 가능함.
  * 안드로이드 로컬 Room DB는 '오프라인 캐시' 역할만 수행.

## ADR-002: Client-side Image Pre-processing
* **Status**: Accepted
* **Context**: Mini PC의 디스크 용량 한계(수십 GB) 및 업로드 대역폭 제약.
* **Decision**: 클라이언트(안드로이드/웹)에서 서버 전송 전 WebP 변환 및 리사이징(장축 1920px, 80% 퀄리티, < 2MB)을 강제 수행.
* **Consequence**:
  * 서버 CPU 및 메모리 압박을 차단하고 스토리지 수명을 크게 연장.
  * 백엔드는 2MB 초과 요청을 차단하는 Validation 가드만 유지.

## ADR-003: Backend Framework & Database Selection
* **Status**: Accepted
* **Context**: Phase 4 AI 연동 편의성 및 데이터 이식성 확보 필요.
* **Decision**: Python FastAPI + PostgreSQL (Docker, pgvector 확장 활성화).
* **Consequence**:
  * 추후 LangChain/LlamaIndex 등 Python 생태계 AI 도구와의 원활한 결합.
  * Repository 패턴을 적용하여 향후 DB 인프라(로컬 $\rightarrow$ Supabase/RDS) 교체 비용 최소화.

## ADR-004: Native Keyboard STT Integration
* **Status**: Accepted
* **Context**: 앱 자체 Speech-to-Text 패키지 개발 비용과 유지보수 부담.
* **Decision**: Phase 1~3에서는 단말 OS/키보드(Gboard, 삼성 키보드 등)의 음성 마이크 입력을 표준으로 채택하고, 자체 STT 전용 파이프라인 개발은 유예함.
* **Consequence**: 앱 코드 단순화 및 OS 레벨의 안정적인 음성 인식 성능 확보.