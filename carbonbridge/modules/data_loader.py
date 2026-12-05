
from pathlib import Path

import pandas as pd
import streamlit as st


# Proje klasörünün konumunu belirle
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Demo Excel dosyasının konumu
DEMO_FILE = (
    PROJECT_DIR
    / "data"
    / "CARBONBRIDGE_EAF_Demo_Veriset.xlsx"
)

# Beklenen Excel sayfaları
REQUIRED_SHEETS = [
    "company_profile",
    "production_data",
    "energy_data",
    "material_inputs",
    "factor_register",
    "investment_scenarios",
]


def load_excel_file(file):
    """Excel dosyasındaki tüm çalışma sayfalarını okur."""

    try:
        excel_data = pd.read_excel(
            file,
            sheet_name=None,
            engine="openpyxl"
        )

        return excel_data, None

    except Exception as error:
        return None, f"Excel dosyası okunamadı: {error}"


def validate_excel_sheets(excel_data):
    """Gerekli çalışma sayfalarının varlığını kontrol eder."""

    missing_sheets = [
        sheet
        for sheet in REQUIRED_SHEETS
        if sheet not in excel_data
    ]

    if missing_sheets:
        return False, missing_sheets

    return True, []


@st.cache_data
def load_demo_data():
    """Projeye eklenen hazır demo verisini yükler."""

    if not DEMO_FILE.exists():
        return None, f"Demo dosyası bulunamadı: {DEMO_FILE}"

    excel_data, error = load_excel_file(DEMO_FILE)

    if error:
        return None, error

    is_valid, missing_sheets = validate_excel_sheets(
        excel_data
    )

    if not is_valid:
        return None, (
            "Eksik çalışma sayfaları: "
            + ", ".join(missing_sheets)
        )

    return excel_data, None


def get_data_summary(excel_data):
    """Her çalışma sayfasının satır ve sütun sayısını verir."""

    summary = []

    for sheet_name, dataframe in excel_data.items():
        summary.append({
            "Çalışma Sayfası": sheet_name,
            "Satır Sayısı": len(dataframe),
            "Sütun Sayısı": len(dataframe.columns),
        })

    return pd.DataFrame(summary)
