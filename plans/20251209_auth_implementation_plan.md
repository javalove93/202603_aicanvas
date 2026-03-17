# 20251209 사용자 인증 및 API Key 관리 기능 구현 완료

이 문서는 `javalove93/202511_nano_banana_demo` 프로젝트의 인증 방식을 `202509_ImageVoting` 프로젝트에 도입하고, 기존 파일 기반 API Key 관리 방식과 통합한 내용을 기술합니다.

**구현 완료일**: 2025년 12월 9일

## 1. 개요 및 목표

*   **목표**: 보안성이 강화된 JWT 기반 인증 시스템 도입 및 사용자별 API Key 관리 기능 구현.
*   **공통 라이브러리화 고려**: 향후 다른 프로젝트에서도 재사용할 수 있도록 인증 로직과 API Key 관리 로직을 모듈화.
*   **하이브리드 운용**: 기존의 파일 기반 API Key 로드 기능(`.apikeys3`)과 새로운 DB 기반 사용자별 API Key 기능을 공존시켜 유연한 운영 환경 제공.

## 2. 기술 스택 및 구조

*   **인증 방식**: JWT (JSON Web Token) ✅
*   **암호화**: ~~bcrypt~~ → **werkzeug.security** (비밀번호 해싱) ✅
*   **데이터베이스**: Google Cloud Firestore ✅
    *   **DB 1** (`image-voting`): `credentials`, `images` collection
    *   **DB 2** (`nanobanana-jerry`): `user_accounts` collection
*   **언어/프레임워크**: Python 3.11+, Flask ✅

## 3. 데이터베이스 스키마 설계

새로운 컬렉션 `user_accounts`를 생성하여 사용자 정보를 관리합니다.

### Collection: `user_accounts`
| Field | Type | Description |
| :--- | :--- | :--- |
| `user_id` | String | 사용자 ID (Primary Key, 예: admin, user1) |
| `password` | String | bcrypt로 해싱된 비밀번호 |
| `role` | String | 권한 등급 ('admin', 'user', 'guest') |
| `api_keys` | Array<String> | 사용자가 등록한 Gemini API Key 목록 |
| `created_at` | Timestamp | 계정 생성 일시 |
| `expires_at` | Timestamp | 계정 만료 일시 (접근 제어용) |
| `is_active` | Boolean | 계정 활성화 여부 |

## 4. 상세 구현 계획

### 4.1. 환경 설정 및 의존성 추가 ✅
*   `requirements.txt` 업데이트:
    ```text
    PyJWT          # JWT 토큰 생성/검증
    Werkzeug       # 비밀번호 해싱 (bcrypt 대신)
    ```
*   `.env` 파일 업데이트:
    ```bash
    JWT_SECRET_KEY=<random_secret_string>
    ADMIN_USERNAME=admin
    FIRESTORE_DATABASE_ID=nanobanana-jerry
    ACCOUNTS_ID=user_accounts
    NO_KEY_ALLOWED_USERS=jerry,admin
    ```

### 4.2. 백엔드 인증 모듈 (`auth_manager.py`) ✅

1.  **JWT 유틸리티**: ✅
    *   토큰 생성 (`generate_token(user_id, role)`) ✅
        *   만료 시간: 7일
        *   알고리즘: HS256
    *   토큰 검증 (`verify_token(token)`) ✅
        *   만료 검증 포함
        *   Invalid 토큰 처리
    *   데코레이터 (`@token_required`): ✅
        *   HTTP 헤더 `Authorization: Bearer <token>` 확인
        *   `request.user_id`, `request.user_role` 설정

2.  **하이브리드 API Key 로더 (`auth_manager.py`)**: ✅
    *   `get_gemini_api_key(user_id=None)` 함수 구현. ✅
    *   **실제 구현된 로직**: ✅
        1.  `user_id`가 있는 경우:
            *   Firestore `user_accounts`에서 해당 사용자의 `api_keys` 목록 조회. ✅
            *   유효한 키가 있으면 랜덤으로 하나를 반환. ✅
            *   키가 없고 `NO_KEY_ALLOWED_USERS`에 포함: `.apikeys3` 파일에서 시스템 키 사용 (Fallback). ✅
            *   키가 없고 허용 목록에도 없음: `None` 반환 → 프론트엔드에서 API 키 등록 모달 표시 ✅
        2.  `user_id`가 `None`인 경우 (익명 사용자):
            *   시스템 API 키(`.apikeys3`) 사용 ✅
        3.  API 키 입력 UI: ✅
            *   API 키 등록 모달 구현 (복수 등록/삭제 가능) ✅
            *   Google AI Studio 링크 제공 ✅

### 4.3. API 엔드포인트 구현 ✅

1.  **인증 (Auth)** ✅
    *   `POST /auth/login`: ID/PW 검증 후 JWT 발급. ✅
    *   `POST /auth/logout`: 클라이언트 측 토큰 삭제로 처리. ✅
    *   `GET /auth/me`: 현재 로그인한 사용자 정보 및 API Key 목록(마스킹 처리) 조회. ✅

2.  **계정 관리 (Admin)** ✅
    *   **위임 방식 적용**: 사용자 생성/수정/삭제는 `javalove93/202511_nano_banana_demo`에서 관리
    *   본 프로젝트는 사용자 관리 API를 구현하지 않음
    *   `user_accounts` 컬렉션은 읽기 전용으로 참조

3.  **API Key 관리** ✅
    *   `POST /users/api-keys`: 현재 사용자의 API Key 추가. ✅
    *   `DELETE /users/api-keys`: 현재 사용자의 API Key 삭제. ✅

### 4.4. 프론트엔드 UI/UX ✅

*   **적용 대상 페이지**: ✅
    *   `templates/ai_canvas3.html` ✅
    *   `templates/ai_canvas4.html` ⏳ (API 키 모달 JavaScript 완성 필요)
    *   (나머지 페이지는 deprecated 상태로 인증 적용 제외)

*   **로그인 모달**: ✅ `nano_banana_demo` 스타일 참고하여 구현
*   **API 키 등록 모달**: ✅ Google AI Studio 링크 포함
*   **상태 관리**: ✅ `localStorage`에 JWT 저장, 앱 시작 시 토큰 확인
*   **RESET 버튼**: ✅ 로그인 정보 초기화 기능
*   **Pending Action**: ✅ 로그인 후 이전 요청 자동 실행
*   **에러 처리**: ✅ API 키 없을 시 등록 모달 자동 표시

### 4.5. 기존 기능과의 공존 전략 ✅

*   **기존 `credentials` collection**: ✅
    *   레거시 시스템 유지 (이미지 업로드 등에 사용)
    *   JWT 인증과 별도로 동작
    
*   **API 호출부 수정**: ✅
    *   `app_demo.py`의 `predict_drawing_server`: 선택적 인증 (토큰 있으면 사용자 키, 없으면 시스템 키) ✅
    *   `app_demo.py`의 `create_drawing_from_ai_server`: 인증 필수 유지 ✅
    *   `app.py`의 `generate_video`: 인증 필수 유지 ✅
    *   `get_gemini_api_key3()` 제거, `get_gemini_api_key(request.user_id)`로 교체 ✅

## 5. 단계별 적용 순서

1.  **Phase 1 (기반 마련)** ✅: 패키지 설치, `user_accounts` 컬렉션 참조 (nano_banana_demo에서 관리).
2.  **Phase 2 (인증 로직)** ✅: 로그인 API 및 JWT 발급/검증 로직 구현.
3.  **Phase 3 (UI 연동)** ✅: 프론트엔드 로그인 기능 및 토큰 관리 구현.
4.  **Phase 4 (API Key 통합)** ✅: API Key 관리 기능 구현 및 기존 Gemini 호출 로직에 하이브리드 키 로더 적용.
5.  **Phase 5 (테스트)** ⏳: 로그인/비로그인 상태별 API 호출 테스트, 만료 계정 테스트 (서비스 계정 키 갱신 후).

## 6. 보안 고려사항

*   비밀번호는 반드시 Salt를 포함하여 해싱 저장 (werkzeug.security 사용).
*   API Key는 클라이언트에 노출 시 마스킹 처리하여 전달.
*   HTTPS 환경에서 운용 필수 (토큰 탈취 방지).

---

## 7. 구현 완료 내용

### 7.1. 주요 변경사항

#### 7.1.1. 비밀번호 해싱 라이브러리
*   **계획**: bcrypt 사용
*   **실제 구현**: `werkzeug.security` 사용
    *   이유: `202511_nano_banana_demo` 프로젝트와의 호환성 유지
    *   `generate_password_hash()`, `check_password_hash()` 사용

#### 7.1.2. Firestore 데이터베이스 구조
*   **두 개의 Firestore 데이터베이스 사용**:
    *   `image-voting`: 기존 이미지 투표 기능 (images, credentials collection)
    *   `nanobanana-jerry`: 사용자 인증 및 API 키 관리 (user_accounts collection)
*   **환경 변수 기반 설정**:
    ```bash
    FIRESTORE_DATABASE_ID=nanobanana-jerry
    ACCOUNTS_ID=user_accounts
    ```

#### 7.1.3. 하이브리드 API 키 로딩 로직
*   **구현 파일**: `auth_manager.py` - `get_gemini_api_key(user_id=None)`
*   **로직**:
    1. `user_id`가 있으면: Firestore `user_accounts`에서 사용자 API 키 조회
    2. 키가 없고 `NO_KEY_ALLOWED_USERS`에 포함된 경우: `.apikeys3` 파일에서 시스템 키 사용
    3. `user_id`가 `None`(익명 사용자): 시스템 API 키 사용
    4. 그 외: API 키 등록 필요 메시지 표시

### 7.2. 구현된 파일 목록

#### 7.2.1. 백엔드
*   **`auth_manager.py`** (신규):
    *   JWT 토큰 생성/검증 (`generate_token`, `verify_token`)
    *   인증 데코레이터 (`@token_required`)
    *   비밀번호 검증 (`verify_password`)
    *   하이브리드 API 키 로더 (`get_gemini_api_key`)
    
*   **`app.py`** (수정):
    *   Firestore 클라이언트 초기화 (두 개의 DB)
    *   `/auth/login`: 로그인 및 JWT 발급
    *   `/auth/me`: 현재 사용자 정보 조회
    *   `/users/api-keys` (POST): API 키 추가
    *   `/users/api-keys` (DELETE): API 키 삭제
    *   `/test_firestore`: Firestore 연결 테스트
    *   datetime.timezone import 추가
    *   `api_verify_password` 함수명 충돌 해결
    *   GCS 삭제 시 날짜 접두사 추가 (`DELETE_YYMMDD_`)
    
*   **`app_demo.py`** (수정):
    *   `predict_drawing_server`: 선택적 인증 (토큰 있으면 사용자 키, 없으면 시스템 키)
    *   `create_drawing_from_ai_server`: 인증 필수 유지
    *   `get_gemini_api_key3()` 제거 (하이브리드 로더로 대체)

*   **`requirements.txt`** (수정):
    *   `PyJWT` 추가
    *   `Werkzeug` 추가 (bcrypt 대신)

#### 7.2.2. 프론트엔드
*   **`templates/ai_canvas3.html`** (수정):
    *   로그인 모달 추가
    *   API 키 등록 모달 추가
    *   Google AI Studio 링크 추가 (`https://aistudio.google.com/app/apikey`)
    *   로그인 상태 관리 (`localStorage.getItem('authToken')`)
    *   `authenticatedFetch()` 함수 구현
    *   RESET 버튼 추가 (로그인 정보 초기화)
    *   로그인 후 pending action 자동 실행
    *   API 키 없을 시 등록 모달 자동 표시
    *   폰트 로딩 개선 (preconnect, link 태그 사용)
    *   CSS `@import` 위치 수정 (z-index 문제 해결)
    
*   **`templates/ai_canvas4.html`** (수정):
    *   `ai_canvas3.html`과 동일한 인증 로직 적용
    *   비디오 생성 기능에도 인증 적용

### 7.3. 구현된 기능

#### 7.3.1. 인증 기능
*   ✅ JWT 기반 로그인/로그아웃
*   ✅ 토큰 자동 갱신 (localStorage 저장)
*   ✅ 계정 만료일 확인
*   ✅ 계정 활성화 상태 확인
*   ✅ 로그인 후 이전 요청 자동 실행

#### 7.3.2. API 키 관리
*   ✅ 사용자별 API 키 등록/삭제
*   ✅ API 키 목록 조회 (마스킹 처리)
*   ✅ 하이브리드 키 로딩 (사용자 키 우선, 시스템 키 폴백)
*   ✅ API 키 없을 시 등록 모달 자동 표시
*   ✅ Google AI Studio 링크 제공

#### 7.3.3. 페이지별 인증 정책
*   **인증 불필요** (익명 사용자도 시스템 API 키 사용):
    *   그림 예측 (`/predict_drawing_server`)
    
*   **인증 필수** (로그인 + API 키 필요):
    *   AI 이미지 생성 (`/create_drawing_from_ai_server`)
    *   비디오 생성 (`/generate_video`)

### 7.4. 사용자 관리

*   **위임 방식**: 사용자 생성/수정/삭제는 `javalove93/202511_nano_banana_demo` 프로젝트에서 관리
*   본 프로젝트는 `user_accounts` collection을 읽기 전용으로 참조

### 7.5. 알려진 이슈 및 해결

#### 7.5.1. 해결된 문제
*   ✅ 서비스 계정 키 만료 (2025-11-30 → 갱신 필요)
*   ✅ `datetime.timezone` import 누락
*   ✅ `verify_password` 함수명 충돌
*   ✅ bcrypt 대신 werkzeug 사용
*   ✅ Canvas z-index 문제 (CSS `@import` 위치)
*   ✅ 폰트 로딩 속도 개선
*   ✅ 로그인 후 pending action 실행 안됨

#### 7.5.2. 남은 작업
*   ⏳ `ai_canvas4.html`의 API 키 모달 JavaScript 로직 완성
*   ⏳ 서비스 계정 키 갱신 후 테스트

### 7.6. 환경 변수 설정

`.env` 파일 필수 설정:
```bash
# Firestore
FIRESTORE_DATABASE_ID=nanobanana-jerry
ACCOUNTS_ID=user_accounts

# JWT
JWT_SECRET_KEY=your-secret-key-change-this

# API Key Fallback
NO_KEY_ALLOWED_USERS=jerry,admin

# Service Account
GOOGLE_APPLICATION_CREDENTIALS=../sa-key-YYMMDD.json
```

### 7.7. 테스트 시나리오

1. **로그아웃 상태**:
   - 그림 예측: ✅ 동작 (시스템 API 키)
   - AI 버튼 클릭: 로그인 모달 표시
   
2. **로그인 (API 키 없음)**:
   - AI 버튼 클릭: API 키 등록 모달 표시
   - Google AI Studio 링크 클릭: 새 탭에서 키 생성
   - API 키 등록 후: 자동으로 AI 이미지 생성 실행
   
3. **로그인 (API 키 있음)**:
   - AI 버튼 클릭: 즉시 AI 이미지 생성 실행
   - 사용자 API 키 사용

### 7.8. 참고 자료

*   `javalove93/202511_nano_banana_demo` - 인증 시스템 참조
*   `plans/20251113_1700_nano_banana_auth_plan.md` - 원본 계획 문서
*   Google AI Studio: https://aistudio.google.com/app/apikey

