from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

# ===============================
# 1. APP INITIALIZATION
# ===============================

app = FastAPI(title="Explainable Hybrid Movie Recommender")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

print("Starting backend...")

# ===============================
# 2. LOAD DATA (ONCE AT STARTUP)
# ===============================

ratings = pd.read_csv("../data/ml-100k/csv/ratings.csv")
movies = pd.read_csv("../data/ml-100k/csv/movies.csv")

# ===============================
# 3. CONTENT-BASED SETUP
# ===============================

movies["genres"] = movies["genres"].str.split("|")

genre_matrix = movies["genres"].str.join("|").str.get_dummies(sep="|")
content_similarity = cosine_similarity(genre_matrix)

# ===============================
# 4. COLLABORATIVE FILTERING SETUP
# ===============================

user_movie_matrix = ratings.pivot_table(
    index="userId",
    columns="movieId",
    values="rating"
)

user_similarity = cosine_similarity(user_movie_matrix.fillna(0))
user_similarity_df = pd.DataFrame(
    user_similarity,
    index=user_movie_matrix.index,
    columns=user_movie_matrix.index
)

print("Data and similarity matrices loaded")

# ===============================
# 5. EXPLANATION FUNCTION
# ===============================

def explain_recommendation(input_idx, rec_idx):
    input_genres = set(movies.iloc[input_idx]["genres"])
    rec_genres = set(movies.iloc[rec_idx]["genres"])

    common = input_genres.intersection(rec_genres)

    if common:
        return (
            "Recommended because it shares genres "
            + ", ".join(common)
            + " and is liked by users similar to you."
        )
    else:
        return "Recommended because it is liked by users similar to you."

# ===============================
# 6. HYBRID RECOMMENDER (OPTIMIZED)
# ===============================

def hybrid_recommend(user_id, movie_title, top_n=5,
                     alpha=0.6, beta=0.4):

    print("Running hybrid recommendation")

    movie_idx = movies[movies["title"] == movie_title].index[0]
    content_scores = content_similarity[movie_idx]

    # Top similar users
    similar_users = user_similarity_df[user_id].sort_values(
        ascending=False
    )[1:6]

    collab_scores = pd.Series(0.0, index=movies["movieId"])

    for sim_user, sim_score in similar_users.items():
        user_ratings = user_movie_matrix.loc[sim_user].dropna()
        collab_scores[user_ratings.index] += sim_score * user_ratings

    collab_scores = collab_scores / similar_users.sum()

    # IMPORTANT OPTIMIZATION:
    # Only consider top 100 content-similar movies
    top_content_indices = np.argsort(content_scores)[-100:]

    hybrid_scores = {}

    for idx in top_content_indices:
        movie_id = movies.iloc[idx]["movieId"]
        hybrid_scores[movie_id] = (
            alpha * content_scores[idx] +
            beta * collab_scores.get(movie_id, 0)
        )

    # Sort and remove input movie itself
    ranked = sorted(
        hybrid_scores.items(),
        key=lambda x: x[1],
        reverse=True
    )

    ranked = [
        (mid, score) for mid, score in ranked
        if mid != movies.iloc[movie_idx]["movieId"]
    ][:top_n]

    results = []

    for movie_id, score in ranked:
        rec_idx = movies[movies["movieId"] == movie_id].index[0]

        results.append({
            "title": movies.loc[rec_idx, "title"],
            "genres": movies.loc[rec_idx, "genres"],
            "explanation": explain_recommendation(movie_idx, rec_idx)
        })

    return results

# ===============================
# 7. API ENDPOINTS
# ===============================

@app.get("/")
def root():
    return {"message": "Movie Recommender API is running"}

@app.get("/recommend")
def recommend(user_id: int, movie: str):

    print("Request received")

    if movie not in movies["title"].values:
        return {"error": "Movie not found"}

    if user_id not in user_movie_matrix.index:
        return {"error": "User not found"}

    recommendations = hybrid_recommend(user_id, movie)

    return {
        "user_id": user_id,
        "input_movie": movie,
        "recommendations": recommendations
    }
@app.get("/movies")
def get_movies():
    return {
        "movies": sorted(movies["title"].tolist())
    }

