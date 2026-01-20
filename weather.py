import requests
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, timedelta

API_KEY = " "  

def get_asos_safe(station_id="108", start=None, end=None):
    all_data = []
    current_dt = start
    while current_dt <= end:
        s = current_dt.strftime("%Y%m%d")
        url = "http://apis.data.go.kr/1360000/AsosHourlyInfoService/getWthrDataList"
        params = {
            "serviceKey": API_KEY,
            "dataCd": "ASOS",
            "dateCd": "HR",
            "numOfRows": 100,
            "pageNo": 1,
            "stnIds": station_id,
            "startDt": s,
            "startHh": "01",
            "endDt": s,
            "endHh": "23",
            "dataType": "JSON"
        }
        response = requests.get(url, params=params)
        result = response.json()
        header = result['response']['header']
        if header['resultCode'] != "00":
            raise Exception(f"⚠ API 오류 발생: {header['resultMsg']} (코드: {header['resultCode']})")
        items = result['response']['body']['items']['item']
        all_data.extend(items)
        current_dt += timedelta(days=1)

    df = pd.DataFrame(all_data)
    df['tm'] = pd.to_datetime(df['tm'])
    df = df[['tm', 'pa', 'ws', 'rn']]
    df = df.rename(columns={'pa': '기압', 'ws': '풍속', 'rn': '강수량'})

    df['기압'] = df['기압'].astype(float)
    df['풍속'] = df['풍속'].astype(float)
    df['강수량'] = pd.to_numeric(df['강수량'], errors='coerce').fillna(0.0)

    df.set_index('tm', inplace=True)

    # 파생 변수
    df['기압변화율'] = df['기압'].diff() * -1
    df['풍속변화율'] = df['풍속'].diff()

    return df
input_date_str = input("날짜를 YYYYMMDD 형식으로 입력하세요 (예: 20251101): ")
input_date = datetime.strptime(input_date_str, "%Y%m%d")

# API는 오늘 자료 미제공 → 기준일이 오늘이면 어제로 조정
today = datetime.today()
if input_date >= today:
    print("입력일은 오늘 이후 날짜가 될 수 없으므로 어제로 설정합니다.")
    input_date = today - timedelta(days=1)

end_date = input_date
start_date = end_date - timedelta(days=2)  # 최근 3일 범위

df = get_asos_safe(station_id="108", start=start_date, end=end_date)
print(df.head())

plt.figure(figsize=(12, 10))

plt.subplot(3, 1, 1)
plt.plot(df.index, df['기압'], color='blue', label='기압(hPa)')
plt.ylabel("기압(hPa)")
plt.legend()

plt.subplot(3, 1, 2)
plt.plot(df.index, df['풍속'], color='red', label='풍속(m/s)')
plt.ylabel("풍속(m/s)")
plt.legend()

plt.subplot(3, 1, 3)
plt.bar(df.index, df['강수량'], color='green', label='강수량(mm)')
plt.ylabel("강수량(mm)")
plt.legend()

plt.tight_layout()
plt.show()

corr = df[['기압', '풍속']].corr().iloc[0, 1]
print(f"\n기압-풍속 상관계수: {corr:.2f}")

if corr < -0.5:
    print("해석: 기압이 감소할수록 풍속이 증가하는 뚜렷한 경향이 확인됨 → 저기압 통과시 강풍 가능성.")
elif corr > 0:
    print("해석: 기압과 풍속 사이에 뚜렷한 관계는 보이지 않음.")
else:
    print("해석: 약한 음의 상관관계 존재 → 기압 하강 시 풍속 일부 증가 경향.")

강수시간 = df[df['강수량'] > 0].index
if len(강수시간) > 0:
    print(f"강수 발생 시간: {강수시간[0]} ~ {강수시간[-1]}")
else:
