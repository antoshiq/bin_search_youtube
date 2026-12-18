import pandas as pd
from models import MyHeap, video

df = pd.read_csv('youtube_video.csv')


def top_k_heap(column, k: int):
    heap = MyHeap()

    if column == "engagement_rate":
        temp_df = df[df["view_count"] > 0].copy()
        temp_df["engagement_rate"] = (temp_df["like_count"] + temp_df["comment_count"]) / temp_df["view_count"]
    else:
        temp_df = df

    for i in temp_df.itertuples():
        val = getattr(i, column)

        if len(heap) < k:
            v = video(i.title, f"https://youtube.com/watch?v={i.video_id}", i.channel_name, i.channel_id, i.view_count, i.like_count, i.comment_count)
            heap.push(val, v)
        else:
            if val > heap.peek()[0]:
                heap.pop()
                v = video(i.title, f"https://youtube.com/watch?v={i.video_id}", i.channel_name, i.channel_id, i.view_count, i.like_count, i.comment_count)
                heap.push(val, v)

    result = []
    while len(heap) > 0:
        item = heap.pop()
        result.append(item[1])

    result.reverse()

    return result


def get_top_views(k):

    return top_k_heap("view_count", k)

def get_top_likes(k):

    return top_k_heap("like_count", k)

def get_top_comms(k):

    return top_k_heap("comment_count", k)

def get_top_engage(k):

    return top_k_heap("engagement_rate", k)
