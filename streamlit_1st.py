# Library 사용 방법
# Library : 도서관 (지식 : 다른 사람이 발견한 것)
import streamlit as st
from datetime import datetime, timedelta
from tools.weather import *
import folium
from streamlit_folium import folium_static
import json
import requests
import os

# 세계시간 데이터 추가
world_time = {
    "뉴욕": -14,
    "로스앤젤레스": -17,
    "런던": -9,
    "파리": -8,
    "베를린": -8,
    "도쿄": 0,
    "베이징": -1,
    "시드니": 1,
    "모스크바": -6,
    "두바이": -5
}


# 서울 지도 관련 함수
def load_seoul_geojson():
    # 서울시 행정구역 GeoJSON 데이터 불러오기
    geojson_path = "seoul_districts.geojson"
    
    if not os.path.exists(geojson_path):
        # 서울시 행정구역 데이터 URL
        url = "https://raw.githubusercontent.com/southkorea/seoul-maps/master/kostat/2013/json/seoul_municipalities_geo.json"
        response = requests.get(url)
        with open(geojson_path, "w", encoding="utf-8") as f:
            f.write(response.text)
    
    with open(geojson_path, "r", encoding="utf-8") as f:
        return json.load(f)

def highlight_district(district_name):
    # 서울 지도 생성
    m = folium.Map(location=[37.5665, 126.9780], zoom_start=11)
    
    # GeoJSON 데이터 불러오기
    seoul_geo = load_seoul_geojson()
    
    # 스타일 함수 정의
    def style_function(feature):
        current_district = feature["properties"]["name"]
        if current_district == district_name:
            return {
                "fillColor": "#ff7800",
                "color": "#000000",
                "weight": 2,
                "fillOpacity": 0.7
            }
        else:
            return {
                "fillColor": "#1f77b4",
                "color": "#000000",
                "weight": 1,
                "fillOpacity": 0.3
            }
    
    # GeoJSON 레이어 추가
    folium.GeoJson(
        seoul_geo,
        name="서울시 행정구역",
        style_function=style_function,
        tooltip=folium.GeoJsonTooltip(fields=["name"], aliases=["구 이름:"], localize=True)
    ).add_to(m)
    
    return m

# 메인 코드
st.title("간단한 채팅 어플리케이션")

# 사이드바, 메뉴 UI버튼 추가 
with st.sidebar:
    st.header("질문 메뉴")
    
    question_type = st.radio("질문 유형 선택", 
                             ["없음", "날씨", "세계시간", "도움말"])
    if question_type == '없음':
        print("없음")

# 채팅 대화를 기억하는 공간을 만들기
if 'messages' not in st.session_state:
    welcome_msg = "안녕하세요 영생봇입니다. 왼쪽에서 질문 유형을 선택하세요."
    st.session_state.messages = []
    st.session_state.messages.append({'role': 'assistant', 'content': welcome_msg})

# message를 주고받으면 : 화면에 보여줘야함
for message in st.session_state.messages:
    with st.chat_message(message['role']):
        st.markdown(message['content'])
        
        # 지도 표시 (메시지가 서울 구 이름이고 assistant 응답일 경우)
        if message['role'] == 'assistant' and 'map_district' in message:
            st.subheader(f"{message['map_district']} 위치")
            map_figure = highlight_district(message['map_district'])
            folium_static(map_figure)

# 채팅 시작
if prompt := st.chat_input("메시지를 입력하시오"):
    with st.chat_message("User"):
        st.markdown(prompt)

    # 사용자 메시지를 기록
    st.session_state.messages.append({'role': 'User', 'content': prompt})

    # 응답 메시지 생성 - response_message 초기화
    response_message = {'role': 'assistant', 'content': ''}
    
    if question_type == "세계시간":
        if prompt in world_time.keys():
            city_time = datetime.now() + timedelta(hours=world_time[prompt])
            response = f"{prompt} : {city_time.strftime('%m월 %d일 %H:%M')}"
        else:
            response = '잘못된 입력입니다. 도시명을 정확히 입력하세요.'
        
        response_message['content'] = response
        
    elif question_type == '날씨': 
        if prompt in seoul_loc.keys():
            nx = seoul_loc[prompt]['nx']
            ny = seoul_loc[prompt]['ny']
            response = get_weather_today(nx, ny)
            
            # 응답 메시지와 함께 지도 표시할 구 정보 추가
            response_message = {
                'role': 'assistant', 
                'content': response,
                'map_district': prompt  # 지도에 표시할 구 정보 추가
            }
        else: 
            response = '잘못된 입력입니다. 서울 지역을 입력하세요 (ex. 강남구)'
            response_message['content'] = response
            
    elif '날씨' in prompt:
        response = get_weather_today()
        response_message['content'] = response
        
    else: 
        response = f"당신의 질문 : {prompt}"
        response_message['content'] = response

    # 응답을 표시
    with st.chat_message("assistant"):
        st.markdown(response_message['content'])
        
        # 지도 표시 (구 이름이 있는 경우)
        if 'map_district' in response_message:
            st.subheader(f"{response_message['map_district']} 위치")
            map_figure = highlight_district(response_message['map_district'])
            folium_static(map_figure)
    
    # 응답을 기록
    st.session_state.messages.append(response_message)