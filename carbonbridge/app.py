
import streamlit as st
import pandas as pd
import plotly.express as px

from modules.data_loader import (
    load_demo_data,
    load_excel_file,
    validate_excel_sheets,
    get_data_summary
)

from modules.data_validation import (
    validate_production_data
)

from modules.emissions_engine import (
    calculate_energy_kpis,
    calculate_direct_emissions,
    check_supplier_data
)

from modules.cbam_report import (
    create_reporting_summary,
    create_evidence_register,
    export_reporting_summary
)

from modules.investment_optimizer import (
    evaluate_investments,
    optimize_investments
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="CARBONBRIDGE",
    page_icon="🌱",
    layout="wide"
)


# --------------------------------------------------
# CUSTOM DESIGN
# --------------------------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #F5F7F6;
    }

    section[data-testid="stSidebar"] {
        background-color: #123B3B;
    }

    section[data-testid="stSidebar"] * {
        color: white;
    }

    .main-title {
        color: #123B3B;
        font-size: 36px;
        font-weight: 800;
        letter-spacing: 1px;
    }

    .subtitle {
        color: #607675;
        font-size: 15px;
        margin-bottom: 25px;
    }

    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid #E1E9E6;
        padding: 18px;
        border-radius: 12px;
    }

    .info-note {
        background-color: #EAF1EF;
        padding: 14px;
        border-radius: 10px;
        color: #244A47;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-title">CARBONBRIDGE</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Carbon Data. Smarter Industry. | '
    'İhracatçı KOBİler için SKDM Veri ve Yeşil Yatırım Platformu'
    '</div>',
    unsafe_allow_html=True
)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("CARBONBRIDGE")
st.sidebar.caption("Sürdürülebilir sanayi karar destek platformu")

page = st.sidebar.radio(
    "MENÜ",
    [
        "Ana Panel",
        "Veri Yönetimi",
        "Veri Kalitesi",
        "Enerji Performansı",
        "SKDM Raporlama",
        "Yeşil Yatırım"
    ]
)

st.sidebar.divider()

data_mode = st.sidebar.radio(
    "Veri Kaynağı",
    ["Demo Veri", "Kendi Verim"]
)


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

if "excel_data" not in st.session_state:
    st.session_state.excel_data = None

if data_mode == "Demo Veri":

    excel_data, error = load_demo_data()

    if error:
        st.error(error)
        st.stop()

else:

    uploaded_file = st.sidebar.file_uploader(
        "Excel dosyanı yükle",
        type=["xlsx"]
    )

    if uploaded_file is None:
        st.info(
            "Kendi verilerinle devam etmek için "
            "Excel dosyanı yükle."
        )
        st.stop()

    excel_data, error = load_excel_file(uploaded_file)

    if error:
        st.error(error)
        st.stop()

    is_valid, missing = validate_excel_sheets(excel_data)

    if not is_valid:
        st.error(
            "Eksik çalışma sayfaları: "
            + ", ".join(missing)
        )
        st.stop()


# --------------------------------------------------
# DATA TABLES
# --------------------------------------------------

company = excel_data["company_profile"]
production = excel_data["production_data"]
energy = excel_data["energy_data"]
materials = excel_data["material_inputs"]
investments = excel_data["investment_scenarios"]

company_info = dict(
    zip(company["field"], company["value"])
)

total_production = production["finished_product_ton"].sum()

total_electricity = (
    energy["eaf_electricity_kwh"].sum()
    + energy["rolling_electricity_kwh"].sum()
)

total_gas = (
    energy["natural_gas_eaf_scm"].sum()
    + energy["natural_gas_reheating_scm"].sum()
)

energy_kpis = calculate_energy_kpis(
    energy,
    production
)

quality_results = validate_production_data(production)

supplier_status = check_supplier_data(materials)


# --------------------------------------------------
# PAGE 1: DASHBOARD
# --------------------------------------------------

if page == "Ana Panel":

    st.title("İşletme Genel Bakışı")

    st.caption(
        f"{company_info.get('company_name', 'İşletme')} | "
        f"{company_info.get('reporting_period', '')}"
    )

    if data_mode == "Demo Veri":
        st.info(
            "Gösterilen veriler sentetik demo senaryosudur; "
            "gerçek işletme verisi değildir."
        )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Toplam Üretim",
        f"{total_production:,.0f} ton"
    )

    col2.metric(
        "Elektrik Tüketimi",
        f"{total_electricity:,.0f} kWh"
    )

    col3.metric(
        "Doğalgaz Tüketimi",
        f"{total_gas:,.0f} Sm³"
    )

    col4.metric(
        "Veri Dönemi",
        f"{production['period'].nunique()} ay"
    )

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Aylık Üretim")

        fig = px.bar(
            production,
            x="period",
            y="finished_product_ton",
            title="Aylık Nihai Ürün Üretimi",
            labels={
                "period": "Dönem",
                "finished_product_ton": "Üretim (ton)"
            }
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Aylık Elektrik Tüketimi")

        fig = px.line(
            energy_kpis,
            x="period",
            y="total_electricity_kwh",
            markers=True,
            title="Elektrik Tüketim Eğilimi",
            labels={
                "period": "Dönem",
                "total_electricity_kwh": "Elektrik (kWh)"
            }
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Tesis Bilgileri")

    st.write(
        f"**Üretim Rotası:** "
        f"{company_info.get('production_route', '-')}"
    )

    st.write(
        f"**Ana Ürün:** "
        f"{company_info.get('main_product', '-')}"
    )

    st.write(
        f"**Ürün Kodu:** "
        f"{company_info.get('cn_code', '-')}"
    )


# --------------------------------------------------
# PAGE 2: DATA MANAGEMENT
# --------------------------------------------------

elif page == "Veri Yönetimi":

    st.title("Veri Yönetimi")

    st.write(
        "İşletmenin üretim, enerji ve malzeme kayıtlarını incele."
    )

    sheet = st.selectbox(
        "Görüntülenecek veri tablosu",
        list(excel_data.keys())
    )

    st.dataframe(
        excel_data[sheet],
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Veri Seti Özeti")

    st.dataframe(
        get_data_summary(excel_data),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Görüntülenen tabloyu CSV indir",
        data=excel_data[sheet].to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name=f"{sheet}.csv",
        mime="text/csv"
    )


# --------------------------------------------------
# PAGE 3: DATA QUALITY
# --------------------------------------------------

elif page == "Veri Kalitesi":

    st.title("Veri Kalitesi ve Kontrol")

    st.write(
        "Üretim verileri üzerinde temel kalite kontrolleri."
    )

    missing_columns = quality_results["missing_columns"]
    missing_values = quality_results["missing_values"]
    numeric_issues = quality_results["numeric_issues"]
    duplicates = quality_results["duplicate_periods"]

    if missing_columns:
        st.error(
            "Eksik zorunlu sütunlar: "
            + ", ".join(missing_columns)
        )
    else:
        st.success("Zorunlu sütunlar mevcut.")

    st.subheader("Eksik Veriler")

    if missing_values.empty:
        st.success("Üretim tablosunda eksik hücre bulunmadı.")
    else:
        st.dataframe(missing_values, use_container_width=True)

    st.subheader("Sayısal Veri Kontrolü")

    if numeric_issues.empty:
        st.success("Sayısal alanlarda tespit edilen hata yok.")
    else:
        st.dataframe(numeric_issues, use_container_width=True)

    st.subheader("Tekrarlanan Dönemler")

    if duplicates.empty:
        st.success("Tekrarlanan dönem kaydı bulunmadı.")
    else:
        st.warning("Tekrarlanan dönem kayıtları bulundu.")
        st.dataframe(duplicates, use_container_width=True)

    st.subheader("Tedarikçi Verisi")

    if supplier_status["status"] == "incomplete":
        st.warning(
            f"{supplier_status['missing_supplier_records']} "
            "kayıtta tedarikçi emisyon verisi eksik."
        )
    else:
        st.info("Tedarikçi veri durumu kontrol edildi.")


# --------------------------------------------------
# PAGE 4: ENERGY PERFORMANCE
# --------------------------------------------------

elif page == "Enerji Performansı":

    st.title("Enerji Performansı")

    st.caption(
        "Operasyonel enerji göstergeleri. "
        "Bu ekran tek başına ürün bazlı SKDM emisyon hesabı değildir."
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Elektrik Yoğunluğu",
        f"{energy_kpis['electricity_kwh_per_ton'].mean():.2f} kWh/ton"
    )

    col2.metric(
        "Doğalgaz Yoğunluğu",
        f"{energy_kpis['natural_gas_scm_per_ton'].mean():.2f} Sm³/ton"
    )

    st.subheader("Aylık Enerji Göstergeleri")

    st.dataframe(
        energy_kpis[
            [
                "period",
                "total_electricity_kwh",
                "total_natural_gas_scm",
                "electricity_kwh_per_ton",
                "natural_gas_scm_per_ton"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Doğrudan Emisyon Hesabı")

    st.warning(
        "Doğalgaz emisyon faktörü henüz doğrulanmadı. "
        "Örnek bir faktör kullanarak SKDM sonucu üretmiyoruz."
    )

    direct_result = calculate_direct_emissions(
        energy,
        gas_emission_factor=None
    )

    st.info(direct_result["message"])


# --------------------------------------------------
# PAGE 5: CBAM REPORTING
# --------------------------------------------------


elif page == "SKDM Raporlama":

    from io import BytesIO

    st.title("SKDM Raporlama Hazırlığı")

    st.caption(
        "İşletme verilerini raporlama hazırlığı için "
        "bir araya getirir, veri eksikliklerini görünür kılar."
    )

    summary = create_reporting_summary(
        company,
        production,
        energy,
        materials
    )

    summary_df = pd.DataFrame(
        list(summary.items()),
        columns=["Alan", "Değer"]
    )

    st.subheader("Raporlama Özeti")
    st.dataframe(
        summary_df,
        use_container_width=True,
        hide_index=True
    )

    evidence = create_evidence_register()

    st.subheader("Doğrulama Hazırlık Kontrol Listesi")
    st.dataframe(
        evidence,
        use_container_width=True,
        hide_index=True
    )

    supplier_missing = 0

    if "supplier_emissions_status" in materials.columns:
        supplier_missing = int(
            materials["supplier_emissions_status"]
            .astype(str)
            .str.contains(
                "Eksik|incomplete|missing",
                case=False,
                na=False
            )
            .sum()
        )

    quality_df = pd.DataFrame([
        {
            "Kontrol": "Üretim verisi",
            "Kayıt Sayısı": len(production),
            "Eksik Hücre Sayısı": int(production.isna().sum().sum()),
            "Durum": "Kontrol edildi"
        },
        {
            "Kontrol": "Enerji verisi",
            "Kayıt Sayısı": len(energy),
            "Eksik Hücre Sayısı": int(energy.isna().sum().sum()),
            "Durum": "Kontrol edildi"
        },
        {
            "Kontrol": "Malzeme verisi",
            "Kayıt Sayısı": len(materials),
            "Eksik Hücre Sayısı": int(materials.isna().sum().sum()),
            "Durum": "Kontrol edildi"
        },
        {
            "Kontrol": "Tedarikçi emisyon verisi",
            "Kayıt Sayısı": len(materials),
            "Eksik Hücre Sayısı": supplier_missing,
            "Durum": "Eksik veri" if supplier_missing > 0 else "Tamamlandı"
        }
    ])

    st.subheader("Veri Kalitesi Kontrolü")
    st.dataframe(
        quality_df,
        use_container_width=True,
        hide_index=True
    )

    excel_buffer = BytesIO()

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:

        company.to_excel(
            writer,
            sheet_name="company_profile",
            index=False
        )

        production.to_excel(
            writer,
            sheet_name="production_data",
            index=False
        )

        energy.to_excel(
            writer,
            sheet_name="energy_data",
            index=False
        )

        materials.to_excel(
            writer,
            sheet_name="material_inputs",
            index=False
        )

        excel_data["factor_register"].to_excel(
            writer,
            sheet_name="factor_register",
            index=False
        )

        quality_df.to_excel(
            writer,
            sheet_name="data_quality",
            index=False
        )

        evidence.to_excel(
            writer,
            sheet_name="evidence_checklist",
            index=False
        )

        summary_df.to_excel(
            writer,
            sheet_name="reporting_summary",
            index=False
        )

    st.download_button(
        label="SKDM Raporlama Dosyasını Excel İndir",
        data=excel_buffer.getvalue(),
        file_name="CARBONBRIDGE_SKDM_Raporlama_Hazirlik.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    st.download_button(
        label="Raporlama Özetini CSV İndir",
        data=export_reporting_summary(summary),
        file_name="carbonbridge_reporting_summary.csv",
        mime="text/csv"
    )

    st.warning(
        "Bu çıktı demo amaçlı raporlama hazırlık dosyasıdır. "
        "Resmî SKDM beyanı, doğrulama raporu veya sertifika değildir."
    )


# --------------------------------------------------
# PAGE 6: GREEN INVESTMENT
# --------------------------------------------------

elif page == "Yeşil Yatırım":

    st.title("Yeşil Yatırım ve Finansman")

    st.write(
        "Yatırım alternatiflerini maliyet ve geri ödeme "
        "sürelerine göre incele."
    )

    evaluated = evaluate_investments(investments)

    st.subheader("Yatırım Alternatifleri")

    st.dataframe(
        evaluated,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Yatırım tutarları ve tasarruflar demo varsayımlarıdır; "
        "gerçek teklif veya ölçüm sonucu değildir."
    )

    st.divider()

    st.subheader("Bütçe Kısıtı Altında Yatırım Optimizasyonu")

    budget = st.number_input(
        "Yatırım bütçesi (TL)",
        min_value=100000,
        value=3000000,
        step=100000
    )

    if st.button("Yatırımları Optimize Et"):

        result = optimize_investments(
            investments,
            budget
        )

        if result["status"] != "optimized":
            st.warning(result["message"])

        else:
            st.success(result["message"])

            st.metric(
                "Toplam Yatırım",
                f"{result['total_investment_tl']:,.0f} TL"
            )

            st.metric(
                "Yıllık Emisyon Azaltımı",
                f"{result['total_annual_reduction_tco2e']:,.2f} tCO₂e"
            )

            st.metric(
                "Kalan Bütçe",
                f"{result['remaining_budget_tl']:,.0f} TL"
            )

            st.dataframe(
                result["selected_investments"],
                use_container_width=True,
                hide_index=True
            )

    st.divider()

    st.subheader("Finansman Ön Değerlendirmesi")

    st.info(
        "Bu bölüm yatırım maliyeti, tahmini tasarruf, "
        "geri ödeme süresi ve doğrulanmış emisyon azaltımı "
        "verileri tamamlandığında finansman ön değerlendirme "
        "raporu oluşturmak üzere geliştirilecektir."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "CARBONBRIDGE | Carbon Data. Smarter Industry. "
    "| Demo prototipidir; resmî SKDM beyanı veya "
    "bağımsız doğrulama hizmeti değildir."
)
