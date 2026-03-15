import pandas as pd

# Load data
ratings = pd.read_csv("data/ml-100k/csv/ratings.csv")
movies = pd.read_csv("data/ml-100k/csv/movies.csv")

# Compute average rating and count
movie_stats = ratings.groupby("movieId").agg(
    avg_rating=("rating", "mean"),
    rating_count=("rating", "count")
).reset_index()

# Filter movies with enough ratings
popular_movies = movie_stats[movie_stats["rating_count"] >= 50]

# Sort by average rating
popular_movies = popular_movies.sort_values(
    by="avg_rating", ascending=False
)

# Merge with movie titles
popular_movies = popular_movies.merge(
    movies, on="movieId"
)

# Show top 10
print(popular_movies[["title", "avg_rating", "rating_count"]].head(10))
