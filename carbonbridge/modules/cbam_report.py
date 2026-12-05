
import pandas as pd
from datetime import datetime


def create_reporting_summary(
    company_data,
    production_data,
    energy_data,
    material_data
):
    """İşletme ve üretim verilerinden raporlama özeti oluşturur."""

    company = dict(
        zip(company_data["field"], company_data["value"])
    )

    total_production = production_data[
        "finished_product_ton"
    ].sum()

    total_crude_steel = production_data[
        "crude_steel_ton"
    ].sum()

    total_electricity = (
        energy_data["eaf_electricity_kwh"].sum()
        + energy_data["rolling_electricity_kwh"].sum()
    )

    total_natural_gas = (
        energy_data["natural_gas_eaf_scm"].sum()
        + energy_data["natural_gas_reheating_scm"].sum()
    )

    return {
        "company": company.get("company_name", "Belirtilmedi"),
        "facility": company.get("installation_name", "Belirtilmedi"),
        "reporting_period": company.get("reporting_period", "Belirtilmedi"),
        "production_route": company.get("production_route", "Belirtilmedi"),
        "total_finished_product_ton": round(total_production, 2),
        "total_crude_steel_ton": round(total_crude_steel, 2),
        "total_electricity_kwh": round(total_electricity, 2),
        "total_natural_gas_scm": round(total_natural_gas, 2),
        "material_record_count": len(material_data),
        "report_created_at": datetime.now().strftime("%Y-%m-%d %H:%M")
    }


def create_evidence_register():
    """Rapor için gerekli kanıt ve belge kontrol listesini oluşturur."""

    evidence = [
        ["Üretim kayıtları", "Üretim miktarları ve dönemsel kayıtlar"],
        ["Elektrik faturaları", "Elektrik tüketim belgeleri"],
        ["Doğalgaz faturaları", "Yakıt tüketim belgeleri"],
        ["Üretim rotası", "Proses ve tesis açıklamaları"],
        ["Tedarikçi emisyon verileri", "Öncül ürünlere ilişkin doğrulanmış veriler"],
        ["Emisyon faktörleri", "Kaynak, yıl ve metodoloji bilgileri"],
        ["Ölçüm ve kalibrasyon kayıtları", "Ölçüm cihazı ve kalibrasyon kanıtları"]
    ]

    return pd.DataFrame(
        evidence,
        columns=["Belge", "Açıklama"]
    )


def export_reporting_summary(summary):
    """Raporlama özetini CSV dosyasına dönüştürür."""

    dataframe = pd.DataFrame(
        list(summary.items()),
        columns=["Alan", "Değer"]
    )

    return dataframe.to_csv(
        index=False
    ).encode("utf-8-sig")
