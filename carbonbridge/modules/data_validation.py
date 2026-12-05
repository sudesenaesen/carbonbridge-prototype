
import pandas as pd


def check_required_columns(dataframe, required_columns):
    """Gerekli sütunların mevcut olup olmadığını kontrol eder."""

    missing = [
        column
        for column in required_columns
        if column not in dataframe.columns
    ]

    return missing


def check_missing_values(dataframe):
    """Eksik hücreleri sütun bazında sayar."""

    missing = dataframe.isna().sum()

    result = missing[missing > 0].reset_index()
    result.columns = ["Sütun", "Eksik Kayıt Sayısı"]

    return result


def check_numeric_values(dataframe, numeric_columns):
    """Sayısal olması gereken alanları kontrol eder."""

    issues = []

    for column in numeric_columns:
        if column not in dataframe.columns:
            continue

        converted = pd.to_numeric(
            dataframe[column],
            errors="coerce"
        )

        invalid_count = (
            dataframe[column].notna() & converted.isna()
        ).sum()

        negative_count = (converted < 0).sum()

        if invalid_count > 0:
            issues.append({
                "Sütun": column,
                "Kontrol": "Sayısal olmayan değer",
                "Kayıt Sayısı": int(invalid_count)
            })

        if negative_count > 0:
            issues.append({
                "Sütun": column,
                "Kontrol": "Negatif değer",
                "Kayıt Sayısı": int(negative_count)
            })

    return pd.DataFrame(
        issues,
        columns=["Sütun", "Kontrol", "Kayıt Sayısı"]
    )


def check_duplicate_periods(dataframe, period_column="period"):
    """Aynı dönemin birden fazla kez girilip girilmediğini kontrol eder."""

    if period_column not in dataframe.columns:
        return pd.DataFrame()

    duplicates = dataframe[
        dataframe.duplicated(
            subset=[period_column],
            keep=False
        )
    ]

    return duplicates


def validate_production_data(dataframe):
    """Üretim verileri için temel kalite kontrollerini çalıştırır."""

    required_columns = [
        "period",
        "product_name",
        "production_route",
        "crude_steel_ton",
        "finished_product_ton"
    ]

    numeric_columns = [
        "crude_steel_ton",
        "finished_product_ton",
        "process_yield_pct",
        "production_days"
    ]

    missing_columns = check_required_columns(
        dataframe,
        required_columns
    )

    missing_values = check_missing_values(dataframe)

    numeric_issues = check_numeric_values(
        dataframe,
        numeric_columns
    )

    duplicate_periods = check_duplicate_periods(dataframe)

    return {
        "missing_columns": missing_columns,
        "missing_values": missing_values,
        "numeric_issues": numeric_issues,
        "duplicate_periods": duplicate_periods
    }
