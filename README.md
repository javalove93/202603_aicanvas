# Image Voting Application

구글 AI 기반 스마트 애플리케이션 개발 프로젝트를 위한 이미지 투표 애플리케이션입니다.

## 환경 변수 설정

애플리케이션을 실행하기 전에 다음 환경 변수들을 설정해야 합니다:

### 1. 환경 변수 파일 생성

`env.example` 파일을 참고하여 `.env` 파일을 생성하세요:

```bash
cp env.example .env
```

### 2. 필수 환경 변수

`.env` 파일에 다음 값들을 설정하세요:

```env
# Google Cloud Configuration
GOOGLE_CLOUD_PROJECT=your-project-id
GEMINI_API_KEY=your-gemini-api-key

# Google Cloud Storage Configuration
GCS_BUCKET_NAME=your-gcs-bucket-name

# Authentication
JWT_SECRET_KEY=your-secret-key
```

## 보안 주의사항

- `.env` 파일은 절대 GitHub에 업로드하지 마세요
- API 키(`GEMINI_API_KEY`)는 로컬 테스트용으로만 사용하고, 서버 배포 시에는 환경 변수로 별도 관리하세요
- 프로덕션 환경에서는 Google Cloud Secret Manager 사용을 권장합니다

## 실행 방법

```bash
# Python 환경 설정
./setup_venv.sh

# 애플리케이션 실행
./run.sh
```

## 주요 기능

- 이미지 업로드 및 투표
- Google Sheets 연동 (프로필 및 팀 정보)
- 실시간 좋아요 기능
- 이미지 캐싱 시스템
