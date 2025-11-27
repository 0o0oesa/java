# recommender.py
import os
import random
import requests
from bs4 import BeautifulSoup
import google.generativeai as genai

# ====================================================================
# 1. Google Gemini API 설정
# 키 발급: https://aistudio.google.com/app/apikey
# ====================================================================
API_KEY = "AIzaSyBCl4LNlyQb" \
"V6btan_AkZeaYIwKVRaYIs"  # <-- 여기에 발급받은 실제 키를 입력하세요!

try:
    genai.configure(api_key=API_KEY)
    model = genai.GenerativeModel('gemini-pro')
    IS_AI_AVAILABLE = True
except Exception:
    IS_AI_AVAILABLE = False

# 2. 크롤링 함수 (AI가 추천한 제목의 이미지 URL을 실시간으로 가져옴)
def crawl_image_from_web(query, category):
    """제목을 받아 네이버 이미지 검색을 통해 이미지 URL을 크롤링합니다."""
    try:
        url = f"https://search.naver.com/search.naver?where=image&sm=tab_jum&query={query}"
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        
        response = requests.get(url, headers=headers, timeout=5)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        img_tag = soup.find("img", {"class": "_image"})
        
        if img_tag and img_tag.get("src"):
            return img_tag.get("src")
        
    except Exception:
        pass

    return get_fallback_image(category)

def get_fallback_image(category):
    """크롤링 실패 시 사용할 로컬 이미지 파일 이름 반환"""
    defaults = {
        "책": "default_book.jpg",
        "영화": "default_movie.jpg",
        "드라마": "default_movie.jpg",
        "음악": "default_movie.jpg"
    }
    return defaults.get(category, "default_forest.jpg")

# 3. AI 추천 함수 (복합 감정 처리)
def get_dynamic_recommendation(emotion_list, category): 
    """복합 감정(emotion_list)에 맞춰 Gemini AI에게 추천을 요청합니다."""
    if not IS_AI_AVAILABLE:
        primary_emotion = emotion_list[0] if emotion_list else "평온"
        return get_static_recommendation(primary_emotion, category)

    emotion_str = ", ".join(emotion_list)
    
    prompt = f"""
    사용자가 지금 '{emotion_str}'와 같은 복합적인 감정들을 느끼고 있어.
    이 감정들을 모두 아우르거나, 혹은 그 중 하나의 감정이라도 깊이 위로 또는 공감이 될 만한 '{category}' 하나를 추천해줘.
    매번 뻔한 것 말고, 트렌디하거나 숨겨진 명작으로 추천해줘.
    
    답변 형식은 반드시 아래 형식을 지켜줘:
    제목: [제목]
    이유: [이 복합 감정들을 어떻게 아우르는지 따뜻하고 구체적으로 2문장 작성. 추천한 이유가 명확해야 해.]
    """

    try:
        response = model.generate_content(prompt)
        text = response.text

        lines = text.strip().split('\n')
        title = "추천 콘텐츠"
        reason = f"'{emotion_str}' 감정에 대한 특별한 추천입니다."
        
        for line in lines:
            if line.startswith("제목:"):
                title = line.replace("제목:", "").strip()
            elif line.startswith("이유:"):
                reason = line.replace("이유:", "").strip()

        image_url = crawl_image_from_web(f"{title} {category} 포스터", category)

        return {
            "title": title,
            "reason_text": reason,
            "image": image_url,
            "is_crawled": True
        }

    except Exception:
        primary_emotion = emotion_list[0] if emotion_list else "평온"
        return get_static_recommendation(primary_emotion, category)

# 4. 정적 DB (AI 실패 시 비상용)
def get_static_recommendation(emotion, category):
    return {
        "title": "리틀 포레스트",
        "reason_text": f"'{emotion}' 감정을 느끼시는군요. 현재 AI 연결이 원활하지 않아 마음의 여유를 찾아줄 수 있는 기본 힐링 콘텐츠를 추천해 드려요.",
        "image": "default_forest.jpg",
        "is_crawled": False
    }