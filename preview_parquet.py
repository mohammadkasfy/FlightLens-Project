import pyarrow.parquet as pq

file = pq.ParquetFile(
    "data/cleaned/flights_stage1.parquet"
)

batch = next(file.iter_batches(batch_size=100))
df = batch.to_pandas()

print(df.to_string())

df.to_csv("data/cleaned/preview.csv", index=False)