import streamlit as st
from datetime import datetime
import requests as rq
import json
from datetime import datetime, timedelta

from config import APIKEY1

seoul_loc = {
    "서울 전체": {"nx": 60, "ny": 127},
    "강남구": {"nx": 61, "ny": 125},
    "서초구": {"nx": 61, "ny": 125},
    "송파구": {"nx": 62, "ny": 126},
    "용산구": {"nx": 60, "ny": 126},
    "종로구": {"nx": 60, "ny": 127},
    "중구": {"nx": 60, "ny": 127},
    "마포구": {"nx": 59, "ny": 127},
    "서대문구": {"nx": 59, "ny": 127},
    "강서구": {"nx": 58, "ny": 126},
    "양천구": {"nx": 58, "ny": 126},
    "영등포구": {"nx": 58, "ny": 126},
    "동작구": {"nx": 59, "ny": 125},
    "관악구": {"nx": 59, "ny": 125},
    "구로구": {"nx": 58, "ny": 125},
    "금천구": {"nx": 59, "ny": 124},
    "성동구": {"nx": 61, "ny": 127},
    "동대문구": {"nx": 61, "ny": 127},
    "성북구": {"nx": 61, "ny": 127},
    "강북구": {"nx": 61, "ny": 128},
    "도봉구": {"nx": 61, "ny": 129},
    "노원구": {"nx": 61, "ny": 129},
    "중랑구": {"nx": 62, "ny": 128},
    "광진구": {"nx": 62, "ny": 126},
    "강동구": {"nx": 62, "ny": 126}
}

def get_weather_today(nx,ny) :
    # 현재 시간 가져오기
    now = datetime.now()

    TEXT = ''

    # 기상청 API의 발표시간은 02:10, 05:10, 08:10, 11:10, 14:10, 17:10, 20:10, 23:10
    # 가장 최근의 발표 시간 찾기
    if now.hour < 2 or (now.hour == 2 and now.minute < 10):
        # 전날 23시 데이터 사용
        base_date = (now - timedelta(days=1)).strftime("%Y%m%d")
        base_time = "2300"
    elif now.hour < 5 or (now.hour == 5 and now.minute < 10):
        base_date = now.strftime("%Y%m%d")
        base_time = "0200"
    elif now.hour < 8 or (now.hour == 8 and now.minute < 10):
        base_date = now.strftime("%Y%m%d")
        base_time = "0500"
    elif now.hour < 11 or (now.hour == 11 and now.minute < 10):
        base_date = now.strftime("%Y%m%d")
        base_time = "0800"
    elif now.hour < 14 or (now.hour == 14 and now.minute < 10):
        base_date = now.strftime("%Y%m%d")
        base_time = "1100"
    elif now.hour < 17 or (now.hour == 17 and now.minute < 10):
        base_date = now.strftime("%Y%m%d")
        base_time = "1400"
    elif now.hour < 20 or (now.hour == 20 and now.minute < 10):
        base_date = now.strftime("%Y%m%d")
        base_time = "1700"
    elif now.hour < 23 or (now.hour == 23 and now.minute < 10):
        base_date = now.strftime("%Y%m%d")
        base_time = "2000"
    else:
        base_date = now.strftime("%Y%m%d")
        base_time = "2300"

    URL = 'http://apis.data.go.kr/1360000/VilageFcstInfoService_2.0/getVilageFcst'
    

    # 압구정동(nx=61, ny=125) 날씨 정보 요청 - 동적 base_date 및 base_time 사용
    full_url = f"{URL}?serviceKey={APIKEY1}&pageNo=1&numOfRows=100&dataType=JSON&base_date={base_date}&base_time={base_time}&nx={nx}&ny={ny}"

    print(f"요청 시간: {base_date} {base_time}")
    response = rq.get(full_url)

    print(response.content)

    data = json.loads(response.content.decode('utf-8'))

    # 필요한 데이터만 추출
    if data['response']['header']['resultCode'] == '00':
        items = data['response']['body']['items']['item']
        
        # 날짜-시간별로 데이터 정리
        forecast_by_datetime = {}
        
        for item in items:
            date = item['fcstDate']
            time = item['fcstTime']
            category = item['category']
            value = item['fcstValue']
            
            # 날짜+시간을 키로 사용
            key = f"{date} {time}"
            
            if key not in forecast_by_datetime:
                forecast_by_datetime[key] = {}
                
            forecast_by_datetime[key][category] = value
        
        # 필요한 정보만 출력
        print("서울 압구정동 날씨 예보\n")
        
        for key, info in sorted(forecast_by_datetime.items()):
            date_obj = datetime.strptime(key, "%Y%m%d %H%M")
            formatted_date = date_obj.strftime("%m월 %d일 %H시")
            
            # 필수 정보만 추출하되, 해당 키가 없는 경우 처리
            temp = info.get('TMP', info.get('T3H', '정보없음'))  # 기온
            sky = info.get('SKY', '정보없음')                    # 하늘상태
            pty = info.get('PTY', '정보없음')                    # 강수형태
            pop = info.get('POP', '정보없음')                    # 강수확률
            
            # 하늘상태 코드 변환
            sky_status = "알 수 없음"
            if sky == '1': sky_status = "맑음"
            elif sky == '3': sky_status = "구름많음"
            elif sky == '4': sky_status = "흐림"
            
            # 강수형태 코드 변환
            precip_type = "없음"
            if pty == '1': precip_type = "비"
            elif pty == '2': precip_type = "비/눈"
            elif pty == '3': precip_type = "눈"
            elif pty == '4': precip_type = "소나기"
            
            # 출력 - 3시간 간격으로 출력하도록 수정
            if int(key[-4:]) % 300 == 0:  # 00, 03, 06, 09, 12, 15, 18, 21시 데이터만 출력
                TEXT += f"▶ {formatted_date}\n\n"+ f"  기온: {temp}°C\n\n" + f"  하늘: {sky_status}\n\n"+f"  강수: {precip_type} 확률: {pop}% \n\n"
        return TEXT
    else:
        return("API 오류:", data['response']['header']['resultMsg'])