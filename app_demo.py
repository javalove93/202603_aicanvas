import os
import base64
import io
from PIL import Image
from flask import Blueprint, request, jsonify

from google import genai
from google.genai import types # Import types for GenerationConfig
from auth_manager import token_required, get_gemini_api_key

app_demo_bp = Blueprint('app_demo', __name__)

@app_demo_bp.route('/predict_drawing_server', methods=['POST'])
def predict_drawing_server(): # Changed to a synchronous function
    try:
        data = request.json
        image_data_url = data.get('image_data_url')

        if not image_data_url:
            return jsonify({'error': 'No image data provided'}), 400

        # Base64 이미지 데이터 디코딩
        header, encoded = image_data_url.split(",", 1)
        image_data = base64.b64decode(encoded)
        image = Image.open(io.BytesIO(image_data))

        # 선택적 인증: 토큰이 있으면 user_id 추출, 없으면 None (시스템 키 사용)
        user_id = None
        auth_header = request.headers.get('Authorization')
        if auth_header and auth_header.startswith('Bearer '):
            token = auth_header.split(' ')[1]
            try:
                from auth_manager import verify_token
                payload = verify_token(token)
                user_id = payload.get('user_id')
            except:
                pass  # 토큰이 유효하지 않으면 시스템 키 사용
        
        # API 키 가져오기 (user_id가 None이면 시스템 키 사용)
        api_key = get_gemini_api_key(user_id)
        if not api_key:
            return jsonify({'error': 'Gemini API key not available for this user. Please add an API key in your account settings.'}), 500

        client = genai.Client(api_key=api_key)

        # AI 예측 프롬프트
        user_prompt = "이 그림이 무엇인지 예측해서 가장 가능성이 높은 사물들을 콤마로 구분해서 여러 개 말해줘. 예를 들어, '강아지, 고양이' 처럼. 만약 한 단어로 예측하기 어렵다면, '이것은 [예측1], [예측2]일까요?' 와 같이 질문하는 형식으로 대답해줘."

        # Gemini API 호출
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=[user_prompt, image]
        )

        if response.text:
            answer = response.text
            return jsonify({'answer': answer})
        else:
            return jsonify({'error': 'Failed to get prediction from AI'}), 500

    except Exception as e:
        print(f"Server-side prediction error: {e}")
        return jsonify({'error': str(e)}), 500

@app_demo_bp.route('/ai_canvas3')
def ai_canvas3_demo():
    from flask import render_template # render_template 함수를 임포트
    return render_template('ai_canvas3.html')

@app_demo_bp.route('/ai_canvas4')
def ai_canvas4_demo():
    from flask import render_template
    return render_template('ai_canvas4.html')

@app_demo_bp.route('/create_drawing_from_ai_server', methods=['POST'])
@token_required
def create_drawing_from_ai_server():
    try:
        data = request.json
        image_data_url = data.get('image_data_url')

        if not image_data_url:
            return jsonify({'error': 'No image data provided'}), 400

        # API 키를 서버에서 가져오도록 변경
        # token_required 데코레이터에 의해 request.user_id가 설정됨
        api_key = get_gemini_api_key(request.user_id)
        if not api_key:
            return jsonify({'error': 'Gemini API key not available for this user. Please add an API key in your account settings.'}), 500

        # Base64 이미지 데이터 디코딩
        header, encoded = image_data_url.split(",", 1)
        image_data = base64.b64decode(encoded)
        image = Image.open(io.BytesIO(image_data))

        client = genai.Client(api_key=api_key)

        # 프롬프트: 애니메이션 스타일에서 실사 사진 스타일로 변경
        # user_prompt = "Transform this sketch into a photorealistic drawing. Add realistic lighting, shadows, and textures. The background should be a natural setting that matches the subject."
        user_prompt = "이 그림을 완성해줘. 완성된 이미지의 스타일은 애니메이션 스타일로 해줘. 완성된 이미지의 배경도 적절하게 해줘."
        # Gemini API 호출
        generate_content_config = types.GenerateContentConfig(
            response_modalities=["IMAGE", "TEXT"]
        )

        response_stream = client.models.generate_content_stream(
            model='gemini-2.5-flash-image',
            contents=[user_prompt, image],
            config=generate_content_config,
        )

        base64DataFromAI = None
        for chunk in response_stream:
            if chunk.candidates and chunk.candidates[0].content.parts and chunk.candidates[0].content.parts[0].inline_data:
                base64DataFromAI = chunk.candidates[0].content.parts[0].inline_data.data
                break # 첫 번째 이미지 데이터를 찾으면 루프 종료

        if base64DataFromAI:
            # 이미지 바이너리 데이터를 Base64로 인코딩하고 UTF-8 문자열로 변환
            encoded_image_data = base64.b64encode(base64DataFromAI).decode('utf-8')
            return jsonify({'image_data': encoded_image_data})
        else:
            return jsonify({'error': 'Failed to generate image from AI'}), 500

    except Exception as e:
        print(f"Server-side image generation error: {e}")
        import traceback
        print(f"Server-side image generation error traceback: {traceback.format_exc()}")
        return jsonify({'error': str(e)}), 500

