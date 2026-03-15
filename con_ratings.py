import pandas as pd

# Read u.data
ratings = pd.read_csv(
    "data/ml-100k/u.data",
    sep="\t",
    names=["userId", "movieId", "rating", "timestamp"]
)

# Save as CSV
ratings.to_csv(
    "data/ml-100k/csv/ratings.csv",
    index=False
)

print("ratings.csv created successfully")
