# Product Requirements Document (PRD)

## 1. Project Overview
* **Product Name**: LifeLog Archive (라이프로그 일기장)
* **Goal**: 사용자가 과거와 현재의 의미 있는 일상을 날짜 기반으로 영구 아카이빙하고, 선택적으로 외부 블로그에 공개하며, 향후 AI 자연어 질의로 회고할 수 있는 개인화 라이프로그 플랫폼.
* **Target Users**:
  * **Owner (App/Web)**: 모바일/웹을 통해 일기 작성, 수정, 사진 첨부, 비공개/공개 설정 관리.
  * **Public Visitor (Web)**: 도메인 접속을 통해 공개 설정된 포스트와 사진을 타임라인/블로그 형태로 열람.

## 2. Core Functional Requirements
1. **날짜 기반 라이프로깅 (Date-Centric Entry)**:
   * 특정 과거/현재 일자를 선택하여 기록 작성 (기본값: 오늘).
   * 본문 텍스트 입력 및 키보드 네이티브 음성 입력(STT) 지원.
   * 복수 해시태그(`#tag`) 입력 및 메타데이터 자동 파싱.
2. **이미지 최적화 및 첨부**:
   * 클라이언트 단말에서 업로드 전 강제 리사이징 (장축 기준 1920px 이하, WebP 변환, 최대 2MB 제한).
3. **공개 범위 제어 (Visibility Control)**:
   * 각 게시물은 `PRIVATE`(기본) 또는 `PUBLIC` 상태를 가짐.
   * `PUBLIC` 포스트만 비인증 웹 블로그 엔드포인트에 노출.
4. **타임라인 카드 뷰**:
   * 기록이 존재하는 일자만 카드 형태로 시간순(최신순/과거순) 노출.
   * 연/월 이동 점퍼 및 기록 날짜 닷(Dot) 인디케이터 제공.
5. **확장성 및 인증**:
   * 멀티테넌시 대비 모든 리소스는 `user_id`를 기반으로 격리.
   * JWT 기반 인증 파이프라인.
6. **Future Plan (Phase 4)**:
   * 외부 AI API 연동을 통한 pgvector 임베딩 생성 및 자연어 시맨틱 검색.

## 3. Non-Functional Requirements
* **Single Source of Truth**: 모든 영구 데이터는 중앙 PostgreSQL DB에 저장. 클라이언트 로컬 스토리지는 오프라인 캐시 목적으로만 사용.
* **Low Resource Footprint**: Mini PC(Win11 Home, 수십 GB 여유 디스크)의 리소스 한계를 고려하여 서버 내 고부하 연산 및 AI 로컬 서빙 배제.
* **Security & Network**: Cloudflare Tunnel을 통한 포트포워딩 없는 안전한 외부 HTTPS 도메인 노출.