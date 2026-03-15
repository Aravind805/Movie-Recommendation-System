import pandas as pd

users = pd.read_csv(
    "data/ml-100k/u.user",
    sep="|",
    names=["userId", "age", "gender", "occupation", "zipCode"]
)

users.to_csv(
    "data/ml-100k/csv/users.csv",
    index=False
)

print("users.csv created successfully")
