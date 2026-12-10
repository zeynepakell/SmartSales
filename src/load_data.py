import pandas as pd
import psycopg2
from io import StringIO

# CSV dosyasını oku
df = pd.read_csv("data/train.csv")

print("CSV okundu!")
print("Satır sayısı:", len(df))

# PostgreSQL'e bağlan
connection = psycopg2.connect(
    host="localhost",
    port="5432",
    database="smartsales",
    user="kullanici_adim",
    password="sifrem123"
)

cursor = connection.cursor()

print("PostgreSQL bağlantısı başarılı!")

# Mağazaları ekle
stores = df["store"].unique()

for store_id in stores:
    cursor.execute(
        "INSERT INTO stores (store_id) VALUES (%s) ON CONFLICT (store_id) DO NOTHING",
        (int(store_id),)
    )

# Ürünleri ekle
products = df["item"].unique()

for item_id in products:
    cursor.execute(
        "INSERT INTO products (item_id) VALUES (%s) ON CONFLICT (item_id) DO NOTHING",
        (int(item_id),)
    )

# Mağaza ve ürünleri kesin olarak kaydet
connection.commit()

print("Mağazalar ve ürünler eklendi!")

# Satış verilerini hızlı aktarım için hazırla
buffer = StringIO()

df[["date", "store", "item", "sales"]].to_csv(
    buffer,
    index=False,
    header=False
)

buffer.seek(0)

# 913.000 satış kaydını toplu olarak aktar
cursor.copy_expert(
    """
    COPY sales (sale_date, store_id, item_id, sales)
    FROM STDIN
    WITH CSV
    """,
    buffer
)

connection.commit()

print("Satış verileri PostgreSQL'e aktarıldı!")
print("Toplam satış kaydı:", len(df))

cursor.close()
connection.close()

print("Veritabanı bağlantısı kapatıldı.")