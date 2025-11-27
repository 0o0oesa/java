# app.py
from flask import Flask, request, jsonify
from flask_cors import CORS
from ai_engine import analyze_and_compare
from recommender import get_dynamic_recommendation

app = Flask(__name__)
CORS(app)

# 1. 감정 분석 API (복합 감정 리스트 처리)
@app.route('/api/analyze', methods=['POST'])
def analyze_emotion():
    data = request.json
    selected_emotions = data.get('emotion') 
    reason_text = data.get('reason')
    
    # 리스트 안전 처리
    if not isinstance(selected_emotions, list):
        selected_emotions = [selected_emotions] if selected_emotions else []

    # Hugging Face AI 분석
    analysis_result = analyze_and_compare(reason_text, selected_emotions)
    
    return jsonify({
        "status": "success",
        "user_selected": selected_emotions,
        "is_match": analysis_result['is_match'],
        "ai_comment": analysis_result['ai_comment']
    })

# 2. AI 맞춤 추천 API (Gemini + 크롤링)
@app.route('/api/recommend', methods=['POST'])
def recommend_content():
    data = request.json
    selected_emotions = data.get('emotion') 
    category = data.get('category')
    
    if not isinstance(selected_emotions, list):
        selected_emotions = [selected_emotions] if selected_emotions else []

    # Gemini 실시간 추천 호출
    content = get_dynamic_recommendation(selected_emotions, category)
    
    emotion_display = ", ".join(selected_emotions)
    josa = "을"
    if content['title']:
        last_char = content['title'][-1]
        if '가' <= last_char <= '힣':
            code = ord(last_char) - 44032
            josa = "을" if code % 28 != 0 else "를"

    final_message = (
        f"'{emotion_display}' 감정을 느끼는 당신에게, AI가 엄선한 {category} {josa} 소개합니다.\n"
        f"작품명: <{content['title']}>\n\n"
        f"{content['reason_text']}\n"
        "이 작품과 함께 오늘의 복합적인 기분을 정리할 수 있을 거예요 :)"
    )

    image_url = content['image']
    if not content.get('is_crawled', False) and not image_url.startswith("http"):
         image_url = f"/static/images/{image_url}"

    return jsonify({
        "status": "success",
        "category": category,
        "title": content['title'],
        "image_url": image_url,
        "full_message": final_message
    })

if __name__ == '__main__':
    print(">> Mental Care AI Server Started")
    app.run(host='0.0.0.0', port=5005, debug=True)