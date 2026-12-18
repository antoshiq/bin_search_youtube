import pandas as pd
from sklearn.ensemble import IsolationForest
from models import video

df = pd.read_csv('youtube_video.csv')


def find_anomalies(contamination: float = 0.001, count: int = 100):
    """

    Поиск аномальных видео через Isolation Forest из sklearn.
    Берем просмотры, лайки, комменты и вовлеченность.
    Возвращаем самые аномальные видео (с самым маленьким score).

    """

    temp_df = df.copy()
    temp_df["engagement_rate"] = (temp_df["like_count"] + temp_df["comment_count"]) / temp_df["view_count"].replace(0, 1)

    features = temp_df[["view_count", "like_count", "comment_count", "engagement_rate"]]

    model = IsolationForest(contamination=contamination, random_state=42, n_estimators=100)
    temp_df["anomaly"] = model.fit_predict(features)
    temp_df["score"] = model.decision_function(features)

    anomalies = temp_df[temp_df["anomaly"] == -1].sort_values("score", ascending=True)

    result = []
    for i in anomalies.head(count).itertuples():
        v = video(i.title, f"https://youtube.com/watch?v={i.video_id}", i.channel_name, i.channel_id, i.view_count, i.like_count, i.comment_count)
        v.score = round(float(i.score), 4)
        v.engage = round(float(i.engagement_rate), 4)
        result.append(v)

    return result
