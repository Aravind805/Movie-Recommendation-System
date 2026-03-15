import pandas as pd

# Genre names (fixed order in MovieLens 100K)
genres = [
    "Unknown","Action","Adventure","Animation","Children","Comedy","Crime",
    "Documentary","Drama","Fantasy","Film-Noir","Horror","Musical","Mystery",
    "Romance","Sci-Fi","Thriller","War","Western"
]

# Read u.item
movies_raw = pd.read_csv(
    "data/ml-100k/u.item",
    sep="|",
    encoding="latin-1",
    header=None
)

# Extract movieId and title
movies = movies_raw[[0, 1]]
movies.columns = ["movieId", "title"]

# Extract genre flags
genre_flags = movies_raw.iloc[:, 5:24]
genre_flags.columns = genres

# Convert genre flags to genre names
movies["genres"] = genre_flags.apply(
    lambda row: "|".join([g for g in genres if row[g] == 1]),
    axis=1
)

# Save CSV
movies.to_csv(
    "data/ml-100k/csv/movies.csv",
    index=False
)

print("movies.csv created successfully")
