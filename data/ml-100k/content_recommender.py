import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

# ===============================
# 1. LOAD DATA
# ===============================

ratings = pd.read_csv("data/ml-100k/csv/ratings.csv")
movies = pd.read_csv("data/ml-100k/csv/movies.csv")

# ===============================
# 2. BASELINE: POPULARITY-BASED RECOMMENDER
# ===============================

def get_popular_movies(top_n=10, min_ratings=50):
    """
    Recommend top movies based on average rating
    """

    movie_stats = ratings.groupby("movieId").agg(
        avg_rating=("rating", "mean"),
        rating_count=("rating", "count")
    ).reset_index()

    popular = movie_stats[movie_stats["rating_count"] >= min_ratings]
    popular = popular.sort_values(by="avg_rating", ascending=False)

    popular = popular.merge(movies, on="movieId")

    return popular[["title", "avg_rating", "rating_count"]].head(top_n)


# ===============================
# 3. CONTENT-BASED RECOMMENDER (GENRES)
# ===============================

# Prepare genre matrix
movies["genres"] = movies["genres"].str.split("|")
genre_matrix = movies["genres"].str.join("|").str.get_dummies(sep="|")

# Compute cosine similarity
similarity_matrix = cosine_similarity(genre_matrix)


def recommend_by_content(movie_title, top_n=5):
    """
    Recommend movies similar to a given movie based on genres
    """

    if movie_title not in movies["title"].values:
        return f"Movie '{movie_title}' not found in dataset."

    idx = movies[movies["title"] == movie_title].index[0]

    scores = list(enumerate(similarity_matrix[idx]))
    scores = sorted(scores, key=lambda x: x[1], reverse=True)

    scores = scores[1:top_n + 1]

    recommendations = movies.iloc[[i[0] for i in scores]][
        ["title", "genres"]
    ]

    return recommendations


# ===============================
# 4. TESTING
# ===============================

if __name__ == "__main__":

    print("\n🔥 TOP POPULAR MOVIES (BASELINE)\n")
    print(get_popular_movies())

    print("\n🎬 CONTENT-BASED RECOMMENDATIONS\n")
    print(recommend_by_content("Star Wars (1977)"))
