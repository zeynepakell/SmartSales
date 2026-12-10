import pandas as pd
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()


connection = psycopg2.connect(
    host=os.getenv("DB_HOST", "localhost"),
    port=os.getenv("DB_PORT", "5432"),
    database=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)

print("PostgreSQL bağlantısı başarılı!")


query = """
SELECT sale_date, store_id, item_id, sales
FROM sales
ORDER BY sale_date, store_id, item_id;
"""

df = pd.read_sql(query, connection)

print("\nVeritabanından çekilen veriler:")
print(df)

df["sale_date"] = pd.to_datetime(df["sale_date"])


df["year"] = df["sale_date"].dt.year
df["month"] = df["sale_date"].dt.month
df["day"] = df["sale_date"].dt.day
df["day_of_week"] = df["sale_date"].dt.dayofweek

print("\nMakine öğrenmesi için hazırlanan veriler:")
print(df.head())


X = df[[
    "store_id",
    "item_id",
    "year",
    "month",
    "day",
    "day_of_week"
]]

y = df["sales"]

print("\nX boyutu:", X.shape)
print("y boyutu:", y.shape)


split_index = int(len(df) * 0.8)

X_train = X.iloc[:split_index]
X_test = X.iloc[split_index:]

y_train = y.iloc[:split_index]
y_test = y.iloc[split_index:]

print("\nEğitim verisi boyutu:", X_train.shape)
print("Test verisi boyutu:", X_test.shape)


from sklearn.ensemble import RandomForestRegressor

model = RandomForestRegressor(
    n_estimators=100,
    random_state=42,
    n_jobs=-1
)

print("\nModel oluşturuldu!")


print("\nModel eğitiliyor...")

model.fit(X_train, y_train)

print("Model eğitimi tamamlandı!")


import joblib

joblib.dump(model, "models/random_forest_model.pkl")

print("Model models klasörüne kaydedildi!")


print("\nTest verileri üzerinde tahmin yapılıyor...")

y_pred = model.predict(X_test)

print("Tahminler oluşturuldu!")
print("İlk 10 tahmin:")
print(y_pred[:10])


from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import numpy as np

mae = mean_absolute_error(y_test, y_pred)
rmse = np.sqrt(mean_squared_error(y_test, y_pred))
r2 = r2_score(y_test, y_pred)

print("\nModel başarı sonuçları:")
print("MAE:", mae)
print("RMSE:", rmse)
print("R²:", r2)


prediction_df = df.iloc[split_index:].copy()

prediction_df["predicted_sales"] = y_pred

print("\nTahmin sonuçları:")
print(prediction_df[
    ["sale_date", "store_id", "item_id", "sales", "predicted_sales"]
].head())


from psycopg2.extras import execute_values

prediction_records = [
    (
        row.sale_date,
        int(row.store_id),
        int(row.item_id),
        float(row.predicted_sales),
        int(row.sales)
    )
    for row in prediction_df.itertuples(index=False)
]

cursor = connection.cursor()
cursor.execute("TRUNCATE TABLE predictions RESTART IDENTITY;")
print("Eski tahmin kayıtları silindi!")

insert_query = """
INSERT INTO predictions
(prediction_date, store_id, item_id, predicted_sales, actual_sales)
VALUES %s
"""

execute_values(cursor, insert_query, prediction_records)

connection.commit()

print("\nTahminler PostgreSQL'e kaydedildi!")
print("Kaydedilen tahmin sayısı:", len(prediction_records))

connection.close()