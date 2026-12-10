import psycopg2

connection = psycopg2.connect(
    host="localhost",
    port="5432",
    database="smartsales",
    user="kullanici_adim",
    password="sifrem123"
)

cursor = connection.cursor()

cursor.execute("TRUNCATE TABLE sales RESTART IDENTITY")

connection.commit()

print("sales tablosu temizlendi!")

cursor.close()
connection.close()