import streamlit as st
import pandas as pd
import numpy as np
from io import StringIO

st.set_page_config(page_title="CARBONBRIDGE | Demo", page_icon="🌱", layout="wide")

# -------------------------------------------------------------------
# CARBONBRIDGE demo assumptions
# IMPORTANT: All emission factors and investment assumptions below are
# illustrative placeholders for a prototype, NOT official CBAM factors.
# Replace with applicable, verified factors/methodology before real use.
# -------------------------------------------------------------------
ELECTRICITY_FACTOR_KG = 0.42   # illustrative kg CO2e / kWh
NATURAL_GAS_FACTOR_KG = 1.90  # illustrative kg CO2e / Sm3

SAMPLE = pd.DataFrame([
    {"period": "2026-01", "electricity_kwh": 185000, "natural_gas_scm": 42000,
     "production_ton": 620, "precursor_emissions_tco2e": 310},
    {"period": "2026-02", "electricity_kwh": 178000, "natural_gas_scm": 39500,
     "production_ton": 600, "precursor_emissions_tco2e": 295},
    {"period": "2026-03", "electricity_kwh": 192000, "natural_gas_scm": 44000,
     "production_ton": 650, "precursor_emissions_tco2e": 325},
])

INVESTMENTS = pd.DataFrame([
    {"investment": "Verimli motor dönüşümü", "capex_tl": 250000, "annual_saving_tl": 90000,
     "reduction_tco2e": 35, "energy_saving_kwh": 42000},
    {"investment": "Atık ısı geri kazanımı", "capex_tl": 400000, "annual_saving_tl": 150000,
     "reduction_tco2e": 65, "energy_saving_kwh": 58000},
    {"investment": "Enerji izleme ve kontrol sistemi", "capex_tl": 100000, "annual_saving_tl": 45000,
     "reduction_tco2e": 18, "energy_saving_kwh": 21000},
])

REQUIRED = ["period", "electricity_kwh", "natural_gas_scm",
            "production_ton", "precursor_emissions_tco2e"]

def clean_data(df):
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError("Eksik sütunlar: " + ", ".join(missing))
    out = df[REQUIRED].copy()
    for c in REQUIRED[1:]:
        out[c] = pd.to_numeric(out[c], errors="coerce")
    if out[REQUIRED[1:]].isna().any().any():
        raise ValueError("Sayısal sütunlarda boş veya sayıya çevrilemeyen değer var.")
    if (out["production_ton"] <= 0).any():
        raise ValueError("Üretim miktarı sıfırdan büyük olmalıdır.")
    if (out[REQUIRED[1:]] < 0).any().any():
        raise ValueError("Tüketim, üretim ve emisyon değerleri negatif olamaz.")
    return out

def calculate(df):
    result = df.copy()
    result["electricity_tco2e"] = result["electricity_kwh"] * ELECTRICITY_FACTOR_KG / 1000
    result["natural_gas_tco2e"] = result["natural_gas_scm"] * NATURAL_GAS_FACTOR_KG / 1000
    result["total_emissions_tco2e"] = (
        result["electricity_tco2e"] + result["natural_gas_tco2e"]
        + result["precursor_emissions_tco2e"]
    )
    result["emissions_per_ton"] = result["total_emissions_tco2e"] / result["production_ton"]
    return result

st.title("🌱 CARBONBRIDGE")
st.caption("Carbon Data. Smarter Industry. | Demir-çelik sektörü için konsept prototip")
st.warning(
    "DEMO UYARISI: Bu uygulamadaki emisyon faktörleri ve yatırım değerleri sentetiktir. "
    "Resmî SKDM hesabı, doğrulanmış emisyon faktörleri veya mevzuata uygun raporlama yerine geçmez."
)

with st.sidebar:
    st.header("İşletme bilgileri")
    company = st.text_input("İşletme adı", "ABC Demir-Çelik A.Ş.")
    product = st.text_input("Ürün", "Sıcak haddelenmiş çelik")
    cn_code = st.text_input("CN kodu (demo)", "7208")
    st.divider()
    st.subheader("Demo emisyon faktörleri")
    st.write(f"Elektrik: **{ELECTRICITY_FACTOR_KG} kg CO₂e/kWh**")
    st.write(f"Doğalgaz: **{NATURAL_GAS_FACTOR_KG} kg CO₂e/Sm³**")
    st.caption("Bu faktörler yalnızca prototip akışını göstermek için seçilmiştir.")

tab1, tab2, tab3, tab4 = st.tabs([
    "1 · Veri girişi", "2 · Emisyon analizi", "3 · Yatırım analizi", "4 · Rapor"
])

with tab1:
    st.subheader("Enerji ve üretim verilerini sisteme aktarın")
    st.write("Örnek veriyle başlayabilir veya şablona uygun CSV dosyası yükleyebilirsiniz.")
    uploaded = st.file_uploader("CSV dosyası yükle", type=["csv"])
    if uploaded is not None:
        try:
            raw = pd.read_csv(uploaded)
            data = clean_data(raw)
            st.success("Dosya başarıyla okundu.")
        except Exception as e:
            st.error(f"Dosya okunamadı: {e}")
            data = SAMPLE.copy()
    else:
        data = SAMPLE.copy()
        st.info("Şu anda sentetik örnek veri kullanılıyor.")
    st.markdown("**Beklenen CSV sütunları**")
    st.code(", ".join(REQUIRED), language="text")
    edited = st.data_editor(data, use_container_width=True, num_rows="dynamic")
    try:
        data = clean_data(edited)
        st.session_state["cb_data"] = data
        st.success(f"{len(data)} dönemlik kayıt hazır.")
    except Exception as e:
        st.error(str(e))
        st.session_state["cb_data"] = SAMPLE.copy()
    st.download_button(
        "Örnek CSV şablonunu indir",
        SAMPLE.to_csv(index=False).encode("utf-8-sig"),
        file_name="carbonbridge_ornek_veri.csv",
        mime="text/csv"
    )

with tab2:
    st.subheader("Ürün bazlı emisyon hesaplama")
    source = st.session_state.get("cb_data", SAMPLE)
    calc = calculate(clean_data(source))
    total = calc["total_emissions_tco2e"].sum()
    production = calc["production_ton"].sum()
    intensity = total / production
    c1, c2, c3 = st.columns(3)
    c1.metric("Toplam emisyon", f"{total:,.1f} tCO₂e")
    c2.metric("Toplam üretim", f"{production:,.1f} ton")
    c3.metric("Ürün başına emisyon", f"{intensity:.3f} tCO₂e/ton")
    st.markdown("**Dönem bazında hesaplama**")
    st.dataframe(calc, use_container_width=True, hide_index=True)
    component_totals = pd.DataFrame({
        "Emisyon kaynağı": ["Elektrik", "Doğalgaz", "Öncül ürün / hammadde"],
        "Emisyon (tCO₂e)": [
            calc["electricity_tco2e"].sum(),
            calc["natural_gas_tco2e"].sum(),
            calc["precursor_emissions_tco2e"].sum()
        ]
    })
    st.markdown("**Emisyon kaynaklarının dağılımı**")
    st.bar_chart(component_totals.set_index("Emisyon kaynağı"))
    st.caption(
        "Basitleştirilmiş demo sınırı: Bu örnekte dönem üretiminin tek bir ürün olduğu ve "
        "öncül ürün emisyonlarının kullanıcı tarafından tCO₂e olarak girildiği varsayılmıştır. "
        "Gerçek SKDM metodolojisinde tesis/üretim rotası, ürün kapsamı, doğrudan emisyonlar, "
        "uygulanabilir dolaylı emisyonlar ve öncül girdiler ayrı ayrı ele alınmalıdır."
    )

with tab3:
    st.subheader("Yeşil yatırım alternatifleri")
    st.write("Aşağıdaki yatırım verileri örnek senaryo varsayımlarıdır.")
    budget = st.number_input("İşletmenin ayırabileceği yatırım bütçesi (₺)", min_value=0, value=500000, step=25000)
    inv = INVESTMENTS.copy()
    inv["payback_years"] = inv["capex_tl"] / inv["annual_saving_tl"]
    inv["budget_fit"] = inv["capex_tl"] <= budget
    st.dataframe(inv.rename(columns={
        "investment":"Yatırım alternatifi", "capex_tl":"CAPEX (₺)",
        "annual_saving_tl":"Yıllık tasarruf (₺)", "reduction_tco2e":"Tahmini azaltım (tCO₂e/yıl)",
        "energy_saving_kwh":"Enerji tasarrufu (kWh/yıl)",
        "payback_years":"Geri ödeme (yıl)", "budget_fit":"Bütçeye uygun mu?"
    }), use_container_width=True, hide_index=True)
    feasible = inv[inv["budget_fit"]].sort_values(
        ["reduction_tco2e", "annual_saving_tl"], ascending=False
    )
    if len(feasible):
        chosen = feasible.iloc[0]
        st.success(
            f"Basit önceliklendirmeye göre bütçeye sığan en yüksek karbon azaltım seçeneği: "
            f"{chosen['investment']} — {chosen['capex_tl']:,.0f} ₺ CAPEX, "
            f"{chosen['reduction_tco2e']} tCO₂e/yıl tahmini azaltım."
        )
    else:
        st.info("Mevcut bütçeyle tek başına karşılanabilen yatırım alternatifi bulunamadı.")
    st.caption(
        "Bu sürüm yatırım kombinasyonlarını henüz matematiksel optimizasyonla çözmez; "
        "tekil alternatifleri karşılaştırır. Sonraki adımda bütçe kısıtlı 0-1 optimizasyon "
        "modeli eklenebilir. Azaltım değerleri tahminidir; ölçümle doğrulanmalıdır."
    )

with tab4:
    st.subheader("İşletme ön değerlendirme özeti")
    source = st.session_state.get("cb_data", SAMPLE)
    calc = calculate(clean_data(source))
    total = calc["total_emissions_tco2e"].sum()
    production = calc["production_ton"].sum()
    intensity = total / production
    st.markdown(f"### {company}")
    st.write(f"**Ürün:** {product}  |  **CN kodu (demo):** {cn_code}")
    summary = pd.DataFrame([
        ["Toplam üretim", f"{production:,.1f} ton"],
        ["Toplam hesaplanan emisyon", f"{total:,.1f} tCO₂e"],
        ["Ürün başına emisyon yoğunluğu", f"{intensity:.3f} tCO₂e/ton"],
        ["Veri dönemi sayısı", str(len(calc))],
        ["Hesaplama durumu", "Örnek veri / ön değerlendirme"],
    ], columns=["Gösterge", "Sonuç"])
    st.table(summary)
    st.info(
        "Bu çıktı bir banka kredi kararı, resmî SKDM beyanı, doğrulama raporu veya "
        "sertifika değildir. İşletme verileri ve ilgili mevzuat metodolojisiyle uzman "
        "kontrolünden geçirilmesi gereken bir prototip ön değerlendirmesidir."
    )
    report = StringIO()
    report.write("CARBONBRIDGE - DEMO ON DEGERLENDIRME RAPORU\n")
    report.write(f"Isletme: {company}\nUrun: {product}\nCN kodu (demo): {cn_code}\n")
    report.write(f"Toplam uretim: {production:.2f} ton\n")
    report.write(f"Toplam emisyon: {total:.2f} tCO2e\n")
    report.write(f"Urun basina emisyon: {intensity:.4f} tCO2e/ton\n")
    report.write("\nUYARI: Sentetik veri ve temsili faktorlerle uretilmistir; resmi beyan degildir.\n")
    st.download_button(
        "Ön değerlendirme raporunu indir (.txt)",
        report.getvalue().encode("utf-8"),
        file_name="carbonbridge_on_degerlendirme.txt",
        mime="text/plain"
    )
    st.download_button(
        "Hesaplama detaylarını indir (.csv)",
        calc.to_csv(index=False).encode("utf-8-sig"),
        file_name="carbonbridge_emisyon_hesabi.csv",
        mime="text/csv"
    )

st.divider()
st.caption("CARBONBRIDGE | Eğitim ve yarışma prototipi · Demo verileri gerçek işletme verisi değildir.")
