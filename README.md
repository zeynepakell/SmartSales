# SmartSales 📊

## PostgreSQL ve Makine Öğrenmesi Tabanlı Satış Tahmin Sistemi

SmartSales, geçmiş satış verilerini kullanarak mağaza ve ürün bazında satış tahminleri gerçekleştiren bir makine öğrenmesi projesidir

## Projenin Amacı

Bu projenin amacı PostgreSQL veritabanında saklanan satış verilerini Python ve makine öğrenmesi kullanarak analiz etmek ve satış değerlerini tahmin etmek proje içerisinde veritabanı ile makine öğrenmesi modeli arasında iki yönlü veri akışı sağlanmıştır. Satış verileri PostgreSQL üzerinden modele aktarılmakta, modelin ürettiği tahmin sonuçları ise tekrar PostgreSQL veritabanına kaydedilmektedir.

## Kullanılan Teknolojiler

- PostgreSQL
- Docker
- Python
- Pandas
- NumPy
- Scikit-learn
- Random Forest Regressor
- Streamlit
- DBeaver

## Veri Seti

Projede Kaggle Store Item Demand Forecasting Challenge veri seti kullanılmıştır.

Veri setinde:

- 913.000 satış kaydı
- 10 mağaza
- 50 ürün
- 2013–2017 tarih aralığı

bulunmaktadır.

## Makine Öğrenmesi

Model olarak **Random Forest Regressor** kullanılmıştır.

Veriler zamana göre sıralanarak:

- %80 eğitim verisi
- %20 test verisi

olarak ayrılmıştır.

Model performans sonuçları:

| Metrik | Değer |
|---|---:|
| MAE | 7.03 |
| RMSE | 9.21 |
| R² | 0.915 |

Kaggle Veri Seti
       ↓
PostgreSQL
       ↓
Python / Pandas
       ↓
Veri Ön İşleme
       ↓
Random Forest
       ↓
Satış Tahminleri
       ↓
PostgreSQL
       ↓
Flask REST API
       ↓
Streamlit Dashboard

## Veritabanı

Projede dört temel tablo bulunmaktadır:

- **stores:** Mağaza bilgileri
- **products:** Ürün bilgileri
- **sales:** Geçmiş satış kayıtları
- **predictions:** Modelin tahmin sonuçları

Veritabanı sorgularının performansını artırmak amacıyla satış ve tahmin tablolarına indeksler eklenmiştir.

## Dashboard

Streamlit kullanılarak geliştirilen arayüz üzerinden:

- Toplam satış kayıtları görüntülenebilir.
- Model performans metrikleri incelenebilir.
- Mağaza ve ürün bazında filtreleme yapılabilir.
- Gerçek satış ve tahmin değerleri karşılaştırılabilir.

SmartSales/
│
├── backend/
│   ├── api.py
│   └── data/
│       └── train.csv
│
├── docs/
│   ├── SmartSales_Raporu.pdf
│   └── system_architecture.md
│
├── models/
│   └── random_forest_model.pkl
│
├── screenshots/
│
├── sql/
│   ├── create_tables.sql
│   └── create_indexes.sql
│
├── src/
│   ├── app.py
│   ├── database.py
│   ├── load_data.py
│   └── train_model.py
│
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── README.md
└── requirements.txt