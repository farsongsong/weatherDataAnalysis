import requests
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, timedelta

plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

API_KEY = " "

def get_asos_data(station_id="108", target_date=None):
    all_data = []
    for i in range(2, -1, -1):
        day = (target_date - timedelta(days=i)).strftime("%Y%m%d")
        url = "http://apis.data.go.kr/1360000/AsosHourlyInfoService/getWthrDataList"
        params = {
            "serviceKey": API_KEY,
            "dataCd": "ASOS", "dateCd": "HR", "stnIds": station_id,
            "startDt": day, "startHh": "00", "endDt": day, "endHh": "23",
            "numOfRows": 999, "pageNo": 1, "dataType": "JSON"
        }
        res = requests.get(url, params=params).json()
        if res['response']['header']['resultCode'] == "00":
            all_data.extend(res['response']['body']['items']['item'])

    df = pd.DataFrame(all_data)
    df['tm'] = pd.to_datetime(df['tm'])
    df = df[['tm', 'pa', 'ws', 'rn']].rename(columns={'pa': '기압', 'ws': '풍속', 'rn': '강수량'})
    
    for col in ['기압', '풍속', '강수량']:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
    
    return df.set_index('tm')


date_input = input("날짜(YYYYMMDD): ")
target_dt = datetime.strptime(date_input, "%Y%m%d")
if target_dt >= datetime.now(): target_dt = datetime.now() - timedelta(days=1)

df = get_asos_data(target_date=target_dt)

fig, axes = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
df['기압'].plot(ax=axes[0], color='b', title='기압(hPa)')
df['풍속'].plot(ax=axes[1], color='r', title='풍속(m/s)')
df['강수량'].plot(kind='bar', ax=axes[2], color='g', title='강수량(mm)')
plt.tight_layout()
plt.show()

corr = df[['기압', '풍속']].corr().iloc[0, 1]
print(f"\n기압-풍속 상관계수: {corr:.2f}")
rain = df[df['강수량'] > 0]
if not rain.empty:
    print(f"강수 시간: {rain.index[0]} ~ {rain.index[-1]}")
else:
    print("강수 없음")
