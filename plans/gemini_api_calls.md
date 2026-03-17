# Gemini API 호출 코드 (templates/ai_canvas3.html)

이 문서는 `templates/ai_canvas3.html` 파일에서 Gemini API를 호출하는 JavaScript 코드를 설명합니다.

## 1. API 키 관리

### Moved to app_demo.py

Gemini API 호출을 위한 API 키는 `localStorage`에 저장되며, 필요한 경우 서버(`GET /get_key`)로부터 가져오거나 사용자 입력 모달을 통해 설정할 수 있습니다.

```javascript
const API_KEY_STORAGE = 'gemini_api_key';

function getApiKey() {
    return localStorage.getItem(API_KEY_STORAGE);
}

function setApiKey(key) {
    localStorage.setItem(API_KEY_STORAGE, key);
}

function clearApiKey() {
    localStorage.removeItem(API_KEY_STORAGE);
    showApiKeyModal(); // Show the API key modal after clearing
}

async function fetchApiKeyFromServer() {
    try {
        const response = await fetch('/get_key');
        if (!response.ok) {
            throw new Error(`Failed to fetch API key: ${response.statusText}`);
        }
        const key = await response.text(); // Expecting plain text key
        return key.trim();
    } catch (error) {
        console.error("Error fetching API key from server:", error);
        alert("API 키를 서버에서 가져오는 데 실패했습니다.");
        return null;
    }
}

function showApiKeyModal() {
    apiKeyModal.style.display = 'block';
    apiKeyInput.focus();
}

function hideApiKeyModal() {
    apiKeyModal.style.display = 'none';
    apiKeyInput.value = '';
}
```

## 2. 그림 예측 기능 (`predictDrawing`)

### Moved to the backend

이 함수는 캔버스에 그려진 그림을 Gemini API를 사용하여 예측합니다.

- **API Endpoints**: `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent`
- **HTTP Method**: `POST`
- **Request Body**:
  ```json
  {
      "contents": [
          {
              "role": "user",
              "parts": [
                  { "text": "이 그림이 무엇인지 예측해서 가장 가능성이 높은 사물들을 콤마로 구분해서 여러 개 말해줘. 예를 들어, '강아지, 고양이' 처럼. 만약 한 단어로 예측하기 어렵다면, '이것은 [예측1], [예측2]일까요?' 와 같이 질문하는 형식으로 대답해줘." },
                  { "inlineData": { "mimeType": "image/png", "data": "[base64ImageData]" } }
              ]
          }
      ]
  }
  ```

```javascript
async function predictDrawing() {
    const apiKey = getApiKey();
    if (!apiKey) {
        showApiKeyModal();
        return;
    }
    
    const base64Image = canvas.toDataURL('image/png');
    const base64Data = base64Image.split(',')[1];
    
    if (isCanvasBlank(canvas)) {
        predictionTextElement.textContent = "그림을 그리면 AI가 예측해요!";
        return;
    }

    try {
        const userPrompt = "이 그림이 무엇인지 예측해서 가장 가능성이 높은 사물들을 콤마로 구분해서 여러 개 말해줘. 예를 들어, '강아지, 고양이' 처럼. 만약 한 단어로 예측하기 어렵다면, '이것은 [예측1], [예측2]일까요?' 와 같이 질문하는 형식으로 대답해줘.";
        
        const payload = {
            contents: [
                {
                    role: "user",
                    parts: [
                        { text: userPrompt },
                        { inlineData: { mimeType: "image/png", data: base64Data } }
                    ]
                }
            ],
        };
        
        const apiUrl = `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent?key=${apiKey}`;
        
        let response = await fetch(apiUrl, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const result = await response.json();
        const prediction = result.candidates?.[0]?.content?.parts?.[0]?.text || "알 수 없음";

        predictionTextElement.textContent = prediction;

    } catch (error) {
        console.error("그림 예측 오류:", error);
        predictionTextElement.textContent = "알 수 없음";
    }
}
```

## 3. AI 이미지 생성 기능 (`createDrawingFromAI`)

이 함수는 캔버스에 그려진 스케치를 Gemini API를 사용하여 실사 사진 스타일의 이미지로 변환합니다.

- **API Endpoints**: `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent`
- **HTTP Method**: `POST`
- **Request Body**:
  ```json
  {
      "contents": [
          {
              "role": "user",
              "parts": [
                  { "text": "Transform this sketch into a photorealistic drawing. Add realistic lighting, shadows, and textures. The background should be a natural setting that matches the subject." },
                  { "inlineData": { "mimeType": "image/png", "data": "[base64ImageData]" } }
              ]
          }
      ],
      "generationConfig": {
        "responseModalities": ["TEXT", "IMAGE"]
      }
  }
  ```

```javascript
async function createDrawingFromAI() {
    const apiKey = await fetchApiKeyFromServer();
    if (!apiKey) {
        loaderElement.style.display = 'none';
        return;
    }
    
    const base64Image = canvas.toDataURL('image/png');
    const base64Data = base64Image.split(',')[1];
    
    if (isCanvasBlank(canvas)) {
        alert('캔버스에 그림을 그린 후 다시 시도해 주세요.');
        return;
    }
    
    loaderElement.style.display = 'block';

    try {
        const userPrompt = "Transform this sketch into a photorealistic drawing. Add realistic lighting, shadows, and textures. The background should be a natural setting that matches the subject.";
        
        const payload = {
            contents: [
                {
                    role: "user",
                    parts: [
                        { text: userPrompt },
                        { inlineData: { mimeType: "image/png", data: base64Data } }
                    ]
                }
            ],
            generationConfig: {
              responseModalities: ["TEXT", "IMAGE"]
            }
        };
        
        const apiUrl = `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent?key=${apiKey}`;
        
        let response = await fetch(apiUrl, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const result = await response.json();
        const base64DataFromAI = result?.candidates?.[0]?.content?.parts?.find(p => p.inlineData)?.inlineData?.data;

        if (base64DataFromAI) {
            const img = new Image();
            img.src = `data:image/png;base64,${base64DataFromAI}`;
            img.onload = () => {
                ctx.clearRect(0, 0, canvas.width, canvas.height);
                ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
                loaderElement.style.display = 'none';
            };
        } else {
            console.error("AI가 이미지를 생성하지 못했습니다.");
            alert("AI가 이미지를 생성하지 못했습니다. 다시 시도해 주세요.");
            loaderElement.style.display = 'none';
        }

    } catch (error) {
        console.error("그림 생성 오류:", error);
        alert("그림 생성 중 오류가 발생했습니다. 다시 시도해 주세요.");
        loaderElement.style.display = 'none';
        
    }
}
```
