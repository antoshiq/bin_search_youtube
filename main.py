
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from binary_search import get_packed_views, get_packed_comms, get_packed_likes, get_packed_engage
from hashmap_func import get_item_by_id
from heap_func import get_top_views, get_top_likes, get_top_comms, get_top_engage
from bootstrap_func import bootstrap_stat
from lsh_func import find_similar_videos
from isolation_forest_func import find_anomalies
app = FastAPI()

templates = Jinja2Templates("templates")

@app.get("/", response_class=HTMLResponse)
def main(request: Request):

    return templates.TemplateResponse(
        name = "index.html",
        request = request,
        context = {}
    )

@app.get("/result", response_class=HTMLResponse)
def result(id: str = None, request: Request = None):
    if id != None:

        result = get_item_by_id(id)

    return templates.TemplateResponse(
        request=request,
        name = "input_hash.html",
        context = {"result": result}
    )

@app.get("/results", response_class=HTMLResponse)
def results(views: int = None, likes = None, comms = None, engage = None, request: Request = None):

    if views != None:

        result = get_packed_views(views, 100)

    if likes != None:

        result = get_packed_likes(likes, 100)

    if comms != None:

        result = get_packed_comms(comms, 100)

    if engage != None:

        result = get_packed_engage(engage, 100)


    return templates.TemplateResponse(
        request=request,
        name = "input.html",
        context = {"result": result}
    )


@app.get("/heap", response_class=HTMLResponse)
def heap_results(metric: str = "views", k: int = 10, request: Request = None):

    if metric == "views":

        result = get_top_views(k)

    if metric == "likes":

        result = get_top_likes(k)

    if metric == "comms":

        result = get_top_comms(k)

    if metric == "engage":

        result = get_top_engage(k)

    return templates.TemplateResponse(
        request=request,
        name = "input.html",
        context = {"result": result}
    )


@app.get("/bootstrap", response_class=HTMLResponse)
def bootstrap_results(column: str = "view_count", stat: str = "mean", n_iter: int = 1000, seed: int = 42, video_id: str = "", request: Request = None):

    result = bootstrap_stat(column, stat, n_iter, seed, video_id)

    return templates.TemplateResponse(
        request=request,
        name = "input_bootstrap.html",
        context = {"result": result}
    )


@app.get("/similar", response_class=HTMLResponse)
def similar_results(query: str = None, request: Request = None):

    result = []
    if query != None:

        result = find_similar_videos(query, 50)

    return templates.TemplateResponse(
        request=request,
        name = "input_lsh.html",
        context = {"result": result, "query": query}
    )


@app.get("/anomalies", response_class=HTMLResponse)
def anomalies_results(contamination: float = 0.001, count: int = 50, request: Request = None):

    result = find_anomalies(contamination, count)

    return templates.TemplateResponse(
        request=request,
        name = "input_anomalies.html",
        context = {"result": result}
    )

    
    
# "video_id","title","channel_name","channel_id","view_count","like_count","comment_count","published_date","thumbnail"

# sorted_df = df.sort_values(by='published_date', ascending=True)
# print(views_binary_search(100000)[["video_id", "view_count"]].head(10))