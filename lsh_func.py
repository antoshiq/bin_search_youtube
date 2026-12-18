import re
import pandas as pd
from datasketch import MinHash, MinHashLSH
from hashmap_func import get_item_by_id

df = pd.read_csv('youtube_video.csv')

NUM_PERM = 64
THRESHOLD = 0.3

lsh_index = None


def get_shingles(text):

    words = re.findall(r'\w+', str(text).lower())

    if len(words) == 0:
        words = str(text).lower().split()

    return set(words)


def make_minhash(text):

    mh = MinHash(num_perm=NUM_PERM)
    words = get_shingles(text)

    if len(words) > 0:
        mh.update_batch([w.encode("utf-8") for w in words])

    return mh


def build_lsh_index():

    global lsh_index

    lsh = MinHashLSH(threshold=THRESHOLD, num_perm=NUM_PERM)

    for i in df.itertuples():
        mh = make_minhash(i.title)
        lsh.insert(i.video_id, mh)

    lsh_index = lsh


def find_similar_videos(query, count = 50):

    if lsh_index == None:
        build_lsh_index()

    query = query.strip()

    item = get_item_by_id(query)
    if item != None:
        search_title = item.title
        exclude_id = query
    else:
        search_title = query
        exclude_id = None

    query_mh = make_minhash(search_title)
    candidates = lsh_index.query(query_mh)

    result = []
    for vid in candidates:
        if vid == exclude_id:
            continue

        v = get_item_by_id(vid)
        if v != None:
            cand_mh = make_minhash(v.title)
            sim = round(query_mh.jaccard(cand_mh), 3)
            result.append((sim, v))

    result.sort(key=lambda x: x[0], reverse=True)

    return result[:count]
