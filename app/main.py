from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import implicit
import catboost as cb
import pandas as pd
import numpy as np
import pickle
import scipy.sparse as sp

class ColdStartRequest(BaseModel):
    anime_ids: List[int]

app = FastAPI(title="Anime RecSys API", version="1.0.0")

models = {}

@app.on_event("startup")
def load_models():

    with open('models/mappings.pkl', 'rb') as f:
        mappings = pickle.load(f)
        models['real_to_inner_user'] = mappings['real_to_inner_user']
        models['inner_to_real_anime'] = mappings['inner_to_real_anime']
        models['user_item_matrix'] = mappings['user_item_matrix']
    
    als_data = np.load('models/als_model.npz')
    models['als'] = implicit.als.AlternatingLeastSquares(factors=als_data['user_factors'].shape[1])
    models['als'].user_factors = als_data['user_factors']
    models['als'].item_factors = als_data['item_factors']

    models['cb'] = cb.CatBoostRanker()
    models['cb'].load_model('models/catboost_ranker.cbm')

    models['user_feat'] = pd.read_csv('data/processed/user_features.csv')
    models['anime_feat'] = pd.read_csv('data/processed/anime_features.csv')
    models['anime_names'] = pd.read_csv('data/processed/anime_names.csv')

@app.get("/")
def read_root():
    return {"message": "Anime Recommender System is running! Go to /docs to see the API."}

@app.get("/search")
def search_anime(query: str, limit: int = 5):
    df = models['anime_names']
    mask = df['name_ru'].str.contains(query, case=False, na=False)
    results = df[mask].head(limit)

    return [
        {"anime_id": int(row['anime_id']), "title": row['name_ru']}
        for _, row in results.iterrows()
    ]

@app.post("/recommend")
def recommend_cold_start(request: ColdStartRequest, top_n: int = 10):
    real_to_inner_anime = {v: k for k, v in models['inner_to_real_anime'].items()}
    inner_animes = [real_to_inner_anime[aid] for aid in request.anime_ids if aid in real_to_inner_anime]
    if not inner_animes:
        raise HTTPException(status_code=400, detail="Ни одно аниме не найдено в базе.")

    num_items = models['user_item_matrix'].shape[1]
    data = np.ones(len(inner_animes))
    rows = np.zeros(len(inner_animes))
    cols = np.array(inner_animes)

    temp_user_matrix = sp.csr_matrix((data, (rows, cols)), shape=(1, num_items))

    rec_ids, rec_scores = models['als'].recommend(
        userid=0,
        user_items=temp_user_matrix,
        N=50,
        recalculate_user=True,
        filter_already_liked_items=True
    )

    anime_list = [models['inner_to_real_anime'][idx] for idx in rec_ids.flatten()]
    df_pred = pd.DataFrame({'user_id': 0, 'anime_id': anime_list, 'als_score': rec_scores.flatten()})

    df_pred['user_avg_score'] = 8.0
    df_pred['user_anime_count'] = len(inner_animes)

    df_pred = df_pred.merge(models['anime_feat'], on='anime_id', how='left')
    cat_cols = ['kind', 'status', 'rating']
    df_pred[cat_cols] = df_pred[cat_cols].fillna('Unknown')
    df_pred['genres'] = df_pred['genres'].fillna('None')

    X_test = df_pred[['als_score', 'user_avg_score', 'user_anime_count', 'kind', 'status',
                      'episodes', 'duration', 'rating', 'shiki_score', 'genres']]
    df_pred['cb_score'] = models['cb'].predict(X_test)

    top_recs = df_pred.sort_values('cb_score', ascending=False).head(top_n)
    final_recs = top_recs.merge(models['anime_names'], on='anime_id', how='left')

    results = [{"anime_id": int(r['anime_id']), "title": r['name_ru'], "genres": r['genres_y'],
                "cb_score": round(float(r['cb_score']), 2)} for _, r in final_recs.iterrows()]

    return {"user_id": "NEW_USER", "recommendations": results}