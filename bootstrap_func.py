import pandas as pd
import numpy as np
from hashmap_func import get_item_by_id


df = pd.read_csv('youtube_video.csv')

COLUMN_NAMES = {
    "view_count": "Просмотры",
    "like_count": "Лайки",
    "comment_count": "Комментарии",
    "engagement_rate": "Вовлеченность",
}

STAT_NAMES = {
    "mean": "Среднее",
    "median": "Медиана",
}


def bootstrap(values, repeats=1000, statistic=np.mean, seed=42):

    rng = np.random.default_rng(seed)
    n = len(values)
    results = []

    for _ in range(repeats):
        current = rng.choice(values, size=n, replace=True)
        results.append(statistic(current))

    return np.array(results)


def get_video_metric(v, column):
    if column == "engagement_rate":
        return (v.like_count + v.comment_count) / v.view_count if v.view_count > 0 else 0.0
    return float(getattr(v, column))


def bootstrap_stat(column, stat="mean", n_iter=1000, seed=42, video_id=""):

    repeats = int(n_iter)
    seed = int(seed)

    if column == "engagement_rate":
        work_df = df[df["view_count"] > 0].copy()
        work_df["metric_val"] = (work_df["like_count"] + work_df["comment_count"]) / work_df["view_count"]
    else:
        work_df = df.dropna(subset=[column]).copy()
        work_df["metric_val"] = work_df[column].astype(float)

    work_df = work_df[np.isfinite(work_df["metric_val"])]
    x = work_df["metric_val"].to_numpy(dtype=float)
    assert len(x) >= 2, 'Нужно хотя бы 2 наблюдения'

    statistic = np.median if stat == "median" else np.mean

    boot = bootstrap(x, repeats=repeats, statistic=statistic, seed=seed)
    observed = float(statistic(x))
    low, high = np.percentile(boot, [2.5, 97.5])
    low = float(low)
    high = float(high)

    boot_mean = float(np.mean(boot))
    std_err = float(np.std(boot))

    below_pct = round(float(np.mean(x < low) * 100), 2)
    above_pct = round(float(np.mean(x > high) * 100), 2)
    inside_count = int(np.sum((x >= low) & (x <= high)))

    col_name = COLUMN_NAMES.get(column, column)
    stat_name = STAT_NAMES.get(stat, stat)

    if stat == "mean" and below_pct > 65:
        summary = (
            f"С 95% уверенностью истинное среднее по «{col_name}» лежит в [{round(low, 2)} ; {round(high, 2)}]. "
            f"При этом {below_pct}% всех видосов ниже этого интервала — среднее сильно задрано видосами-миллионниками "
            f"(попробуй сравнить с медианой)."
        )
    else:
        summary = (
            f"С 95% уверенностью оценка ({stat_name.lower()}) по «{col_name}» лежит в [{round(low, 2)} ; {round(high, 2)}]. "
            f"Выше интервала — {above_pct}% видосов, ниже — {below_pct}%."
        )

    video_check = None
    if video_id and video_id.strip():
        vid = video_id.strip()
        v = get_item_by_id(vid)
        if v is None:
            video_check = {"not_found": True, "video_id": vid}
        else:
            val = get_video_metric(v, column)
            if val > high:
                verdict = "Выше нормы (выше 95% ДИ)"
            elif val < low:
                verdict = "Ниже нормы (ниже 95% ДИ)"
            else:
                verdict = "В пределах нормы (внутри 95% ДИ)"

            ratio = round(val / observed, 2) if observed != 0 else None
            video_check = {
                "not_found": False,
                "video": v,
                "value": round(val, 4),
                "verdict": verdict,
                "ratio": ratio,
            }

    return {
        "column": col_name,
        "stat": stat_name,
        "n_iter": repeats,
        "seed": seed,
        "sample_size": len(x),
        "original": round(observed, 4),
        "boot_mean": round(boot_mean, 4),
        "ci_low": round(low, 4),
        "ci_high": round(high, 4),
        "std_err": round(std_err, 4),
        "below_pct": below_pct,
        "above_pct": above_pct,
        "inside_count": inside_count,
        "summary": summary,
        "video_check": video_check,
    }