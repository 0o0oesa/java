# ai_engine.py (최종 클린 버전)

# 1. Hugging Face 및 관련 라이브러리(torch, transformers) import 제거
# 이 파일은 이제 순수한 Python 함수로만 구성됩니다.


# 2. 감성 라벨 매핑 함수 (사용되지 않지만 구조 유지를 위해 남겨둠)
def map_label(hf_label):
    """
    이 함수는 현재 사용되지 않습니다.
    """
    label = hf_label.upper()

    if 'POSITIVE' in label or '기쁨' in label or '행복' in label:
        return [
            '기쁨', '행복함', '설렘', '감동적', '감격', '만족', '자신감', 
            '열정', '신남', '안도', '희망', '존경', '호기심', '사랑', '평온'
        ]
    
    if 'NEGATIVE' in label or '슬픔' in label or '분노' in label or '불안' in label:
        return [
            '슬픔', '우울함', '외로움', '실망', '그리움', '공허함', 
            '무기력', '죄책감', '서운함', '무관심', 
            '분노', '배신감', '억울함', '시기', '질투', '증오', '짜증',
            '불안', '초조', '의심', '걱정', '당황',
            '창피', '지루함', '부러움'
        ]
    
    return ['기타', '평온']


# 3. 분석 및 비교 함수 (Gemini 추천으로 넘어가는 통로로만 사용)
def analyze_and_compare(user_text, selected_emotion_list):
    """
    AI 분석 기능이 완전히 삭제되었으며, Gemini 추천으로 넘어가도록 항상 True를 반환합니다.
    """
    
    return {
        "is_match": True,
        "ai_comment": "⚠️ **[시스템 메시지]** AI 분석 기능이 비활성화되어, 고객님의 선택을 기반으로 추천을 진행합니다."
    }