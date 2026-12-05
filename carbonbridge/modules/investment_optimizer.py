
import pandas as pd


def evaluate_investments(investment_data):
    """Yatırım seçeneklerinin maliyet ve geri ödeme analizini yapar."""

    results = investment_data.copy()

    results["simple_payback_years"] = (
        results["capex_tl_demo"]
        / results["annual_cost_saving_tl_demo"].replace(0, pd.NA)
    )

    results["investment_status"] = (
        "Demo varsayımı - doğrulanmalı"
    )

    return results


def optimize_investments(investment_data, budget_tl):
    """
    Bütçe sınırı altında, emisyon azaltım verisi bulunan
    yatırım seçeneklerini değerlendirir.

    Emisyon azaltımı eksik veya sıfırsa optimizasyon yapmaz.
    """

    required_columns = [
        "investment_option",
        "capex_tl_demo",
        "annual_emission_reduction_tco2e_demo"
    ]

    missing = [
        column for column in required_columns
        if column not in investment_data.columns
    ]

    if missing:
        return {
            "status": "missing_columns",
            "message": f"Eksik sütunlar: {', '.join(missing)}",
            "selected_investments": pd.DataFrame()
        }

    if budget_tl <= 0:
        return {
            "status": "invalid_budget",
            "message": "Yatırım bütçesi sıfırdan büyük olmalıdır.",
            "selected_investments": pd.DataFrame()
        }

    valid = investment_data[
        investment_data["annual_emission_reduction_tco2e_demo"].notna()
        & (investment_data["annual_emission_reduction_tco2e_demo"] > 0)
        & (investment_data["capex_tl_demo"] > 0)
    ].copy()

    if valid.empty:
        return {
            "status": "insufficient_data",
            "message": (
                "Doğrulanmış veya kullanıcı tarafından girilmiş "
                "pozitif emisyon azaltım verisi bulunmuyor. "
                "Optimizasyon yapılamadı."
            ),
            "selected_investments": pd.DataFrame()
        }

    # Küçük ölçekli demo için tüm yatırım kombinasyonlarını tara.
    from itertools import combinations

    best_selection = []
    best_reduction = 0
    best_cost = 0

    rows = valid.to_dict("records")

    for size in range(1, len(rows) + 1):
        for combination in combinations(rows, size):
            total_cost = sum(
                item["capex_tl_demo"] for item in combination
            )

            total_reduction = sum(
                item["annual_emission_reduction_tco2e_demo"]
                for item in combination
            )

            if total_cost <= budget_tl and total_reduction > best_reduction:
                best_selection = list(combination)
                best_reduction = total_reduction
                best_cost = total_cost

    selected = pd.DataFrame(best_selection)

    return {
        "status": "optimized",
        "message": "Bütçe kısıtı altında en yüksek azaltım senaryosu bulundu.",
        "selected_investments": selected,
        "total_investment_tl": best_cost,
        "total_annual_reduction_tco2e": best_reduction,
        "remaining_budget_tl": budget_tl - best_cost
    }
