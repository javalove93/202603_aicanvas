import os
import datetime
import jwt
from werkzeug.security import check_password_hash
import random
import re
from functools import wraps
from flask import request, jsonify, current_app
from google.cloud import firestore

# 환경 변수에서 컬렉션 이름 로드
ACCOUNTS_COLLECTION_ID = os.getenv('ACCOUNTS_ID', 'user_accounts')

# Firestore 인스턴스는 외부에서 주입받거나 여기서 초기화할 수 있음.
# app.py에서 초기화된 db 객체를 사용하는 것이 좋으나, 순환 참조 방지를 위해
# 여기서는 필요할 때 초기화하거나 함수 인자로 받는 패턴을 고려.
# 여기서는 편의상 전역 변수로 관리하되, app.py에서 설정 가능하도록 함.
db = None

def init_db(firestore_client):
    global db
    db = firestore_client

def generate_token(user_id, role="user"):
    """
    JWT 토큰을 생성합니다.
    """
    try:
        secret_key = os.environ.get('JWT_SECRET_KEY')
        if not secret_key:
            raise ValueError("JWT_SECRET_KEY not set in environment variables")

        payload = {
            'exp': datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=7),
            'iat': datetime.datetime.now(datetime.timezone.utc),
            'sub': user_id,
            'role': role
        }
        return jwt.encode(payload, secret_key, algorithm='HS256')
    except Exception as e:
        print(f"Token generation failed: {e}")
        return None

def verify_token(token):
    """
    JWT 토큰을 검증하고 페이로드를 반환합니다.
    """
    try:
        secret_key = os.environ.get('JWT_SECRET_KEY')
        if not secret_key:
            raise ValueError("JWT_SECRET_KEY not set")
            
        payload = jwt.decode(token, secret_key, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return "Expired"
    except jwt.InvalidTokenError:
        return "Invalid"
    except Exception as e:
        print(f"Token verification error: {e}")
        return None

def token_required(f):
    """
    JWT 토큰 인증을 위한 데코레이터.
    Authorization 헤더의 Bearer 토큰을 확인합니다.
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        auth_header = request.headers.get('Authorization')
        
        if auth_header:
            parts = auth_header.split()
            if len(parts) == 2 and parts[0].lower() == 'bearer':
                token = parts[1]
        
        if not token:
            return jsonify({'message': 'Token is missing!'}), 401
        
        payload = verify_token(token)
        if payload == "Expired":
            return jsonify({'message': 'Token has expired!'}), 401
        if payload == "Invalid" or payload is None:
            return jsonify({'message': 'Invalid token!'}), 401
            
        # 사용자 정보를 request 객체에 저장하여 핸들러에서 사용 가능하게 함
        request.user_id = payload['sub']
        request.user_role = payload.get('role', 'user')
        
        return f(*args, **kwargs)
    
    return decorated

def get_gemini_api_key(user_id=None):
    """
    사용자별 API Key를 가져옵니다.
    1. user_id가 있고 유효한 사용자인 경우, Firestore에서 키를 조회.
    2. 키가 없거나 익명 사용자인 경우 환경변수(GEMINI_API_KEY) 사용 시도.
    """
    api_key = None
    
    # 1. 사용자별 키 조회 시도
    if user_id and db:
        try:
            doc_ref = db.collection(ACCOUNTS_COLLECTION_ID).document(user_id)
            doc = doc_ref.get()
            if doc.exists:
                user_data = doc.to_dict()
                api_keys = user_data.get('api_keys', [])
                if api_keys:
                    # 저장된 키 중 랜덤 선택 (또는 로직에 따라 선택)
                    api_key = random.choice(api_keys)
                    print(f"DEBUG: Using user API key for {user_id}")
                    return api_key
        except Exception as e:
            print(f"Error fetching user API key: {e}")

    # 2. Fallback: 환경변수에서 로드
    env_api_key = os.environ.get('GEMINI_API_KEY')
    if env_api_key:
        print(f"DEBUG: Using system GEMINI_API_KEY from environment variables.")
        return env_api_key
    
    return None

def verify_password(plain_password, hashed_password):
    """
    비밀번호를 검증합니다. (werkzeug.security 사용)
    """
    return check_password_hash(hashed_password, plain_password)
