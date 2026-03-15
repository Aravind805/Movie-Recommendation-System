import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

# ===============================
# 1. LOAD DATA
# ===============================

ratings = pd.read_csv("data/ml-100k/csv/ratings.csv")
movies = pd.read_csv("data/ml-100k/csv/movies.csv")

# ===============================
# 2. CONTENT-BASED PART (GENRES)
# ===============================

movies["genres"] = movies["genres"].str.split("|")
genre_matrix = movies["genres"].str.join("|").str.get_dummies(sep="|")

content_similarity = cosine_similarity(genre_matrix)

# ===============================
# 3. COLLABORATIVE FILTERING PART
# ===============================

# Create user–movie matrix
user_movie_matrix = ratings.pivot_table(
    index="userId",
    columns="movieId",
    values="rating"
)

# Compute user similarity
user_similarity = cosine_similarity(user_movie_matrix.fillna(0))
user_similarity_df = pd.DataFrame(
    user_similarity,
    index=user_movie_matrix.index,
    columns=user_movie_matrix.index
)

# ===============================
# 4. HYBRID RECOMMENDER FUNCTION
# ===============================
def explain_recommendation(input_movie_idx, rec_movie_idx, similar_users):
    """
    Generate human-readable explanation for a recommendation
    """

    # Genre overlap
    input_genres = set(movies.iloc[input_movie_idx]["genres"])
    rec_genres = set(movies.iloc[rec_movie_idx]["genres"])
    common_genres = input_genres.intersection(rec_genres)

    # Collaborative signal
    collab_strength = len(similar_users)

    explanation = []

    if common_genres:
        explanation.append(
            f"shares genres {', '.join(common_genres)}"
        )

    explanation.append(
        f"liked by users similar to you"
    )

    return "Recommended because it " + " and ".join(explanation) + "."


def hybrid_recommend(user_id, movie_title, top_n=5,
                     alpha=0.6, beta=0.4):
    """
    alpha → weight for content-based
    beta  → weight for collaborative filtering
    """

    if movie_title not in movies["title"].values:
        return f"Movie '{movie_title}' not found."

    if user_id not in user_movie_matrix.index:
        return f"User '{user_id}' not found."

    # ---- Content-based scores ----
    movie_idx = movies[movies["title"] == movie_title].index[0]
    content_scores = content_similarity[movie_idx]

    # ---- Collaborative scores ----
    similar_users = user_similarity_df[user_id].sort_values(
        ascending=False
    )[1:6]  # top 5 similar users

    collab_scores = pd.Series(0, index=movies["movieId"])

    for sim_user, similarity_score in similar_users.items():
        user_ratings = user_movie_matrix.loc[sim_user].dropna()
        collab_scores[user_ratings.index] += similarity_score * user_ratings

    collab_scores = collab_scores / similar_users.sum()

    # ---- Combine scores ----
    hybrid_scores = {}

    for idx, movie_id in enumerate(movies["movieId"]):
        hybrid_scores[movie_id] = (
            alpha * content_scores[idx]
            + beta * collab_scores.get(movie_id, 0)
        )

    # Sort recommendations
    top_movies = sorted(
        hybrid_scores.items(),
        key=lambda x: x[1],
        reverse=True
    )

    top_movie_ids = [m[0] for m in top_movies[:top_n]]

        # Prepare explainable output
    results = []

    for movie_id in top_movie_ids:
        rec_idx = movies[movies["movieId"] == movie_id].index[0]

        explanation = explain_recommendation(
            movie_idx, rec_idx, similar_users
        )

        results.append({
            "title": movies.loc[rec_idx, "title"],
            "genres": movies.loc[rec_idx, "genres"],
            "explanation": explanation
        })

    return pd.DataFrame(results)



# ===============================
# 5. TEST THE HYBRID SYSTEM
# ===============================

if __name__ == "__main__":
    print("\n🔥 HYBRID RECOMMENDATIONS 🔥\n")
    print(hybrid_recommend(
        user_id=1,
        movie_title="Star Wars (1977)",
        top_n=5
    ))
