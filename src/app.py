import streamlit as st
import pandas as pd
import altair as alt
import requests
import os
from pathlib import Path
from PIL import Image

API_URL = os.getenv("API_URL", "http://127.0.0.1:5000")

# Sekme simgesi: app.py ile aynı klasördeki logo.png (yoksa emoji kullanılır)
LOGO_PATH = Path(__file__).parent / "logo.png"
PAGE_ICON = Image.open(LOGO_PATH) if LOGO_PATH.exists() else "📊"


# =========================================================
# SAYFA AYARLARI
# =========================================================

st.set_page_config(
    page_title="SmartSales | Satış ve Tahmin Analizi",
    page_icon=PAGE_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

# Model eğitiminde elde edilen test sonuçları
MAE = 7.03
RMSE = 9.21
R2 = 0.915


# =========================================================
# TASARIM
# =========================================================

st.markdown("""
<style>
:root {
    --paper: #f1e9d2;
    --ink: #222222;
    --rust: #a63d1f;
    --rule: #222222;
}

/* Serif yazı tipi: ikon fontlarını bozmamak için ikonlar hariç tutuldu */
html, body, .stApp,
.stApp *:not([data-testid="stIconMaterial"]):not(.material-icons):not([class*="material-symbols"]),
[data-testid="stSidebar"] *:not([data-testid="stIconMaterial"]):not(.material-icons):not([class*="material-symbols"]) {
    font-family: Georgia, "Times New Roman", serif;
    color: var(--ink);
}

.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"],
[data-testid="stToolbar"], [data-testid="stSidebar"],
[data-testid="stSidebar"] > div {
    background: var(--paper) !important;
}

.block-container {
    max-width: 1500px;
    padding-top: 1.3rem;
    padding-bottom: 2rem;
}

/* Streamlit üst çubuğu ve alt bilgisi */
[data-testid="stHeader"], [data-testid="stToolbar"],
#MainMenu, footer {
    visibility: hidden;
    height: 0;
}

/* Sol menü */
[data-testid="stSidebar"] {
    border-right: 2px solid var(--ink) !important;
}
[data-testid="stSidebar"] [data-testid="stSelectbox"] > div > div {
    background: #ffffff !important;
    border: 1px solid var(--ink) !important;
    border-radius: 0 !important;
}
[data-testid="stSidebar"] [data-testid="stSelectbox"] label,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span {
    color: var(--ink) !important;
}
[data-testid="stSidebar"] hr, hr {
    border-color: var(--ink) !important;
}
[data-testid="stSidebar"] [data-testid="stAlert"] {
    background: transparent !important;
    border: 1px solid var(--ink) !important;
    border-radius: 0 !important;
}

/* Marka ve başlık */
.brand-wrap {
    padding: 8px 0 15px 0;
    border-bottom: 3px double var(--ink);
}
.brand-row { display: flex; align-items: center; gap: 10px; }
.brand-icon {
    width: 42px; height: 42px; min-width: 42px;
    display: flex; align-items: center; justify-content: center;
    background: transparent; border: 1px solid var(--ink); border-radius: 0;
    box-shadow: none;
}
.brand-name, .page-heading, .hero-title {
    color: var(--ink) !important;
    font-weight: bold;
    letter-spacing: 0;
}
.brand-name { font-size: 23px; line-height: 1.1; }
.brand-sub, .hero-kicker { display: none; }
.brand-tagline { color: var(--ink); font-size: 12px; margin-top: 8px; font-style: italic; }

/* Karşılama alanı: gazete başlığı */
.hero {
    background: transparent;
    color: var(--ink);
    border: 0;
    border-radius: 0;
    box-shadow: none;
    padding: 13px 0 15px 0;
    min-height: auto;
    border-bottom: 3px double var(--ink);
    margin-bottom: 12px;
}
.hero:after { display: none; }
.hero-title { font-size: 30px; margin: 0 0 5px 0; }
.hero-copy { color: var(--ink); font-size: 13px; line-height: 1.5; font-style: italic; }

/* Bölüm başlıkları */
.section-title {
    color: var(--ink);
    font-size: 19px;
    font-weight: bold;
    margin: 14px 0 2px 0;
}
.section-note { color: var(--ink); font-size: 12px; font-style: italic; margin-bottom: 8px; }

/* KPI alanları: kart değil, tek satır gazete cetveli */
.kpi {
    background: transparent;
    border: 0;
    border-top: 1px solid var(--ink);
    border-bottom: 1px solid var(--ink);
    border-radius: 0;
    box-shadow: none;
    padding: 9px 10px;
    min-height: 68px;
}
[data-testid="stHorizontalBlock"] > [data-testid="column"]:not(:first-child) .kpi,
[data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:not(:first-child) .kpi {
    border-left: 1px solid var(--ink);
}
.kpi.purple, .kpi.coral, .kpi.gold { border-top-color: var(--ink); }
.kpi-label {
    color: var(--ink);
    font-size: 12px;
    font-style: italic;
    font-weight: normal;
    letter-spacing: 0;
    margin-bottom: 4px;
}
.kpi-value {
    color: var(--ink);
    font-size: 25px;
    font-weight: bold;
    letter-spacing: 0;
    line-height: 1.05;
}
.kpi-foot { display: none; }

/* Grafik ve sağdaki özetler */
.panel, .detail-card {
    background: transparent;
    border: 0;
    border-radius: 0;
    box-shadow: none;
    padding: 9px 0;
}
.panel { border-bottom: 1px solid var(--ink); }
.panel-heading { color: var(--ink); font-size: 14px; font-weight: bold; }
.panel-sub { color: var(--ink); font-size: 11px; font-style: italic; }
.detail-card {
    border-top: 1px solid var(--ink);
    border-bottom: 1px solid var(--ink);
    min-height: auto;
    margin-bottom: 8px;
}
.detail-card.purple, .detail-card.coral { border-top-color: var(--ink); }
.detail-label { color: var(--ink); font-size: 11px; font-style: italic; font-weight: normal; }
.detail-value { color: var(--ink); font-size: 25px; font-weight: bold; margin-top: 4px; }
.detail-card.coral .detail-value { color: var(--rust); }
.detail-unit { color: var(--ink); font-size: 10px; }

/* Tablo ve genişleticiler */
[data-testid="stDataFrame"] {
    border: 1px solid var(--ink) !important;
    border-radius: 0 !important;
    box-shadow: none !important;
}
[data-testid="stExpander"] {
    background: transparent !important;
    border: 1px solid var(--ink) !important;
    border-radius: 0 !important;
}

/* Genel bileşenleri düzleştir */
button, input, textarea, [data-baseweb="select"] > div {
    border-radius: 0 !important;
}
[data-testid="stAlert"] {
    background: transparent !important;
    border: 1px solid var(--ink) !important;
    border-radius: 0 !important;
}

/* Alt bilgi */
.site-footer {
    text-align: center;
    color: var(--ink);
    font-size: 11px;
    font-style: italic;
    padding: 8px;
}
</style>
""", unsafe_allow_html=True)


def render_html(content):
    """HTML içeriğini Streamlit'te güvenli biçimde biçimlendirerek gösterir."""
    clean_html = "\n".join(
        line.lstrip() for line in content.strip().splitlines()
    )
    st.markdown(clean_html, unsafe_allow_html=True)


# =========================================================
# SOL MENÜ VE FİLTRELER
# =========================================================

with st.sidebar:
    render_html("""
    <div class="brand-wrap">
        <div class="brand-row">
            <div class="brand-icon">
                <svg width="38" height="38" viewBox="0 0 64 64" aria-hidden="true">
                    <polyline points="13,42 24,28 34,36 44,20 52,24" fill="none" stroke="#222222" stroke-width="3" stroke-linejoin="round" stroke-linecap="butt"/>
                    <polyline points="13,38 24,32 34,34 44,26 52,28" fill="none" stroke="#a63d1f" stroke-width="3" stroke-dasharray="5 3" stroke-linejoin="round"/>
                </svg>
            </div>
            <div>
                <div class="brand-name">SmartSales</div>
                <div class="brand-sub">SATIŞ ANALİZ SİSTEMİ</div>
            </div>
        </div>
        <div class="brand-tagline">Veriyi anla, geleceği öngör.</div>
    </div>
    """)

    st.divider()
    st.markdown("**GÖRÜNTÜLEME SEÇENEKLERİ**")

    selected_store = st.selectbox(
        "Mağaza numarası",
        range(1, 11),
        format_func=lambda x: f"Mağaza {x}"
    )

    selected_item = st.selectbox(
        "Ürün numarası",
        range(1, 51),
        format_func=lambda x: f"Ürün {x}"
    )

    st.divider()
    st.markdown("**VERİ KAYNAĞI**")
    st.markdown("**PostgreSQL bağlantısı aktif**")
    st.caption("Satış ve tahmin kayıtları veritabanından okunur.")
    st.divider()
    st.caption("SmartSales · 2026")


# =========================================================
# API ÜZERİNDEN VERİLERİ ALMA
# =========================================================

try:
    # Veritabanı kayıt sayılarını API üzerinden al
    db_response = requests.get(
        f"{API_URL}/db-check",
        timeout=10
    )
    db_response.raise_for_status()

    db_data = db_response.json()

    sales_count = db_data["sales_count"]
    prediction_count = db_data["predictions_count"]

    # Seçilen mağaza ve ürüne ait tahminleri API üzerinden al
    prediction_response = requests.get(
        f"{API_URL}/predictions",
        params={
            "store_id": selected_store,
            "item_id": selected_item,
            "limit": 1000
        },
        timeout=15
    )
    prediction_response.raise_for_status()

    prediction_data = prediction_response.json()

    rows = prediction_data["predictions"]

except requests.exceptions.RequestException as error:
    st.error("Flask API bağlantısı kurulamadı.")
    st.caption(str(error))
    st.stop()

except (KeyError, ValueError) as error:
    st.error("API yanıtı beklenen formatta değil.")
    st.caption(str(error))
    st.stop()


prediction_table = pd.DataFrame(
    [
        {
            "Tarih": row["prediction_date"],
            "Mağaza": row["store_id"],
            "Ürün": row["item_id"],
            "Gerçek Satış": row["actual_sales"],
            "Tahmini Satış": row["predicted_sales"]
        }
        for row in rows
    ],
    columns=[
        "Tarih",
        "Mağaza",
        "Ürün",
        "Gerçek Satış",
        "Tahmini Satış"
    ]
)


# =========================================================
# ANA BAŞLIK VE KARŞILAMA
# =========================================================

render_html("""
<div class="hero">
    <div class="hero-kicker">SMARTSALES / SATIŞ VE TAHMİN ANALİZİ</div>
    <div class="hero-title">Satışlarını keşfet.</div>
    <div class="hero-copy">
        Gerçekleşen satışları inceleyin, model tahminleriyle karşılaştırın
        ve mağaza ile ürün bazında sonuçları takip edin.
    </div>
</div>
""")


# =========================================================
# ÜSTTE KPI ALANLARI
# =========================================================

metric_cols = st.columns(5)

kpi_data = [
    (metric_cols[0], "MAE", f"{MAE:.2f}", "Ortalama mutlak hata", "coral"),
    (metric_cols[1], "RMSE", f"{RMSE:.2f}", "Kök ortalama kare hata", "purple"),
    (metric_cols[2], "R²", f"{R2:.3f}", "Belirlilik katsayısı", "gold"),
    (metric_cols[3], "SATIŞ KAYDI", f"{sales_count:,}", "PostgreSQL satış tablosu", ""),
    (metric_cols[4], "TAHMİN KAYDI", f"{prediction_count:,}", "PostgreSQL tahmin tablosu", "purple")
]

for col, label, value, note, color_class in kpi_data:
    with col:
        render_html(f"""
        <div class="kpi {color_class}">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-foot">{note}</div>
        </div>
        """)



# =========================================================
# GRAFİK VE SON KAYITLAR
# =========================================================

st.markdown(
    '<div class="section-title">Gerçekleşen ve Tahmin Edilen Satışlar</div>',
    unsafe_allow_html=True
)

st.markdown(
    f'<div class="section-note">Mağaza {selected_store} · Ürün {selected_item} · Tüm tahmin geçmişi</div>',
    unsafe_allow_html=True
)

chart_col, detail_col = st.columns([2.5, 1])

if prediction_table.empty:
    with chart_col:
        st.info("Seçilen mağaza ve ürün için tahmin kaydı bulunamadı.")

else:
    prediction_table["Tarih"] = pd.to_datetime(prediction_table["Tarih"])

    # Tüm tahmin kayıtlarını tarihe göre sırala
    all_chart_table = prediction_table.sort_values(
        "Tarih"
    ).reset_index(drop=True)

    # Mevcut tarihleri al
    all_dates = all_chart_table["Tarih"].dt.date.drop_duplicates().tolist()

    # Bir ekranda gösterilecek gün sayısı
    window_size = 30

    # Mağaza ve ürüne özel tarih konumu
    window_key = f"chart_start_{selected_store}_{selected_item}"

    # İlk açılışta en son 30 günü göster
    max_start = max(0, len(all_dates) - window_size)

    if window_key not in st.session_state:
        st.session_state[window_key] = max_start

    # Geçerli aralıkta kalmasını sağla
    st.session_state[window_key] = min(
        st.session_state[window_key],
        max_start
    )

    # Tarih aralığı gezinme butonları
    nav_left, nav_info, nav_right = st.columns([1, 2, 1])

    with nav_left:
        if st.button(
            "← Önceki 30 gün",
            disabled=st.session_state[window_key] == 0,
            key=f"prev_{selected_store}_{selected_item}"
        ):
            st.session_state[window_key] = max(
                0,
                st.session_state[window_key] - window_size
            )

    with nav_right:
        if st.button(
            "Sonraki 30 gün →",
            disabled=st.session_state[window_key] >= max_start,
            key=f"next_{selected_store}_{selected_item}"
        ):
            st.session_state[window_key] = min(
                max_start,
                st.session_state[window_key] + window_size
            )

    # Seçilen 30 günlük aralığı belirle
    start_index = st.session_state[window_key]
    end_index = min(start_index + window_size, len(all_dates))

    start_date = all_dates[start_index]
    end_date = all_dates[end_index - 1]

    with nav_info:
        st.markdown(
            f"<div style='text-align:center; padding-top:8px;'>"
            f"<b>{start_date.strftime('%d.%m.%Y')} – "
            f"{end_date.strftime('%d.%m.%Y')}</b></div>",
            unsafe_allow_html=True
        )

    # Yalnızca seçilen tarih aralığını grafiğe al
    chart_table = all_chart_table[
        all_chart_table["Tarih"].dt.date.between(start_date, end_date)
    ].copy()

    with chart_col:
        render_html("""
        <div class="panel">
            <div class="panel-heading">Günlük satış karşılaştırması</div>
            <div class="panel-sub">Günlük gerçekleşen satışlar ve modelin tahmin ettiği değerler</div>
        </div>
        """)

        series_names = ["Gerçek Satış", "Tahmini Satış"]

        # Görünen bütün tarihleri yatay eksende göster
        tick_values = chart_table["Tarih"].drop_duplicates().tolist()

        newspaper_chart = alt.Chart(chart_table).transform_fold(
            series_names,
            as_=["Seri", "Değer"]
        ).mark_line(strokeWidth=2).encode(
            x=alt.X(
                "Tarih:T",
                title=None,
                axis=alt.Axis(
                  values=tick_values,
                  labelExpr="date(datum.value) + ' ' + ['Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık'][month(datum.value)]",
                  labelOverlap=False,
                  labelAngle=-45,
                  labelFontSize=9,
                  labelPadding=5,
                  labelLimit=100,
                  tickSize=3
)
            ),
            y=alt.Y("Değer:Q", title="Satış adedi"),
            color=alt.Color(
                "Seri:N",
                scale=alt.Scale(
                    domain=series_names,
                    range=["#222222", "#a63d1f"]
                ),
                legend=alt.Legend(orient="bottom", title=None)
            ),
            strokeDash=alt.StrokeDash(
                "Seri:N",
                scale=alt.Scale(
                    domain=series_names,
                    range=[[1, 0], [6, 4]]
                ),
                legend=alt.Legend(orient="bottom", title=None)
            ),
            tooltip=["Tarih:T", "Seri:N", "Değer:Q"]
        ).properties(
            height=270,
            background="#f1e9d2"
        ).configure_view(
            stroke="#222222",
            strokeWidth=1
        ).configure_axis(
            gridColor="#ded5bd",
            domainColor="#222222",
            tickColor="#222222",
            labelColor="#222222",
            titleColor="#222222",
            labelFont="Georgia",
            titleFont="Georgia"
        ).configure_legend(
            labelColor="#222222",
            titleColor="#222222",
            labelFont="Georgia"
        )

        st.altair_chart(
            newspaper_chart,
            use_container_width=True
        )

    with detail_col:
        latest = chart_table.iloc[-1]

        actual_value = int(latest["Gerçek Satış"])
        predicted_value = float(latest["Tahmini Satış"])
        difference = abs(actual_value - predicted_value)

        render_html(f"""
        <div class="detail-card">
            <div class="detail-label">SON KAYDIN GERÇEK SATIŞI</div>
            <div class="detail-value">{actual_value:,}</div>
            <div class="detail-unit">Adet</div>
        </div>
        """)

        st.write("")

        render_html(f"""
        <div class="detail-card purple">
            <div class="detail-label">MODELİN TAHMİNİ</div>
            <div class="detail-value">{predicted_value:.2f}</div>
            <div class="detail-unit">Adet</div>
        </div>
        """)

        st.write("")

        render_html(f"""
        <div class="detail-card coral">
            <div class="detail-label">TAHMİN FARKI</div>
            <div class="detail-value">{difference:.2f}</div>
            <div class="detail-unit">Gerçek satış ile tahmin arasındaki fark · Adet</div>
        </div>
        """)


# =========================================================
# TAHMİN KAYITLARI
# =========================================================

st.markdown('<div class="section-title">Tahmin Kayıtları</div>',
            unsafe_allow_html=True)
st.markdown(
    '<div class="section-note">Seçilen mağaza ve ürüne ait son tahmin sonuçları</div>',
    unsafe_allow_html=True
)

if not prediction_table.empty:
    # Önce gerçek tarihe göre sırala, sonra gösterim biçimine çevir
    display_table = prediction_table.sort_values("Tarih", ascending=False).copy()
    display_table["Tarih"] = display_table["Tarih"].dt.strftime("%d.%m.%Y")
    display_table["Tahmini Satış"] = display_table["Tahmini Satış"].round(2)

    st.dataframe(
        display_table,
        use_container_width=True,
        hide_index=True,
        height=255
    )


# =========================================================
# ALT BİLGİ
# =========================================================

st.divider()
st.markdown(
    """
    <div class="site-footer">
        <strong>SmartSales</strong>
        · PostgreSQL ve Makine Öğrenmesi Tabanlı Satış Tahmin Sistemi
        <br>Veriyi anla, geleceği öngör.
    </div>
    """,
    unsafe_allow_html=True
)