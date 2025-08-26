import pandas as pd

df = pd.read_csv("input.csv")
df_cleaned = df[df["posting_date"] != "Not specified"]
df_cleaned.to_csv("output.csv", index=False)
print("Cleaning complete. Saved to output.csv")