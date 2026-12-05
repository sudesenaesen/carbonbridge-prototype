
import pandas as pd


def calculate_energy_kpis(energy_data, production_data):
    """
    Elektrik ve doğal gaz tüketimlerini üretim miktarına
    göre hesaplar. Bu göstergeler tek başına SKDM
    ürün gömülü emisyonu değildir.
    """

    data = energy_data.merge(
        production_data[
            ["period", "finished_product_ton"]
        ],
        on="period",
        how="left"
    )

    data["total_electricity_kwh"] = (
        data["eaf_electricity_kwh"].fillna(0)
        + data["rolling_electricity_kwh"].fillna(0)
    )

    data["total_natural_gas_scm"] = (
        data["natural_gas_eaf_scm"].fillna(0)
        + data["natural_gas_reheating_scm"].fillna(0)
    )

    data["electricity_kwh_per_ton"] = (
        data["total_electricity_kwh"]
        / data["finished_product_ton"].replace(0, pd.NA)
    )

    data["natural_gas_scm_per_ton"] = (
        data["total_natural_gas_scm"]
        / data["finished_product_ton"].replace(0, pd.NA)
    )

    return data


def calculate_direct_emissions(
    energy_data,
    gas_emission_factor=None
):
    """
    Doğal gaz kaynaklı doğrudan emisyonları hesaplar.

    Emisyon faktörü doğrulanmadıysa sonuç üretmez.
    """

    if gas_emission_factor is None:
        return {
            "status": "factor_missing",
            "message": (
                "Doğal gaz emisyon faktörü doğrulanmadığı "
                "için emisyon hesabı yapılmadı."
            ),
            "data": None
        }

    if gas_emission_factor < 0:
        return {
            "status": "invalid_factor",
            "message": "Emisyon faktörü negatif olamaz.",
            "data": None
        }

    result = energy_data.copy()

    result["natural_gas_total_scm"] = (
        result["natural_gas_eaf_scm"]
        + result["natural_gas_reheating_scm"]
    )

    result["natural_gas_emissions"] = (
        result["natural_gas_total_scm"]
        * gas_emission_factor
    )

    return {
        "status": "calculated",
        "message": "Doğrudan emisyon hesabı tamamlandı.",
        "data": result
    }


def calculate_product_intensity(
    emissions_tco2e,
    production_ton
):
    """
    Doğrulanmış emisyon ve üretim verileri mevcutsa
    ton ürün başına emisyon yoğunluğunu hesaplar.
    """

    if emissions_tco2e is None or production_ton <= 0:
        return None

    return emissions_tco2e / production_ton


def check_supplier_data(material_data):
    """
    Tedarikçi emisyon verilerinin eksik olup olmadığını
    kontrol eder. Eksik verileri sıfır kabul etmez.
    """

    if "supplier_emissions_status" not in material_data.columns:
        return {
            "status": "missing_column",
            "message": "Tedarikçi veri durumu sütunu bulunamadı."
        }

    missing_count = (
        material_data["supplier_emissions_status"]
        .astype(str)
        .str.contains("eksik", case=False, na=True)
        .sum()
    )

    return {
        "status": "incomplete" if missing_count > 0 else "complete",
        "missing_supplier_records": int(missing_count)
    }
