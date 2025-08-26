import pandas as pd

df = pd.read_csv("output.csv")
df = df[df["posting_date"] != "Not specified"]
df_cleaned = df.drop_duplicates(subset=["title", "company", "location", "posting_date"], keep="first")
df_cleaned.to_csv("output2.csv", index=False)

print("Cleaning complete. Saved to output.csv")
