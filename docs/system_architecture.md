
# SmartSales - Sistem Mimarisi

## 1. Proje Mimarisi

SmartSales projesi PostgreSQL veritabanı, Flask REST API
ve Streamlit arayüzünden oluşmaktadır.

Veritabanında saklanan satış ve tahmin verileri Flask API
aracılığıyla Streamlit arayüzüne aktarılmaktadır.

Makine öğrenmesi aşamasında Random Forest algoritması
kullanılarak satış tahminleri oluşturulmakta ve sonuçlar
PostgreSQL veritabanındaki predictions tablosuna kaydedilmektedir.

Uygulama bileşenleri Docker Compose ile yönetilmektedir.