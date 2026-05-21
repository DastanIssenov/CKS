import pandas as pd
from config import (CATEGORY_MAP, SDD_MAP, EMPLOYABLE_MAP, UNEMPLOYED_MAP, DELAY_CREDIT_MAP, REAL_ESTATE_MAP, BUSINESS_MAP, LPH_MAP, INFRA_MAP)

def _binary_has(series: pd.Series) -> pd.Series:
    """1 if value starts with 'Наличие', 0 otherwise."""
    return series.str.startswith("Наличие", na=False).astype(int)


def parse(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # category letter
    df["cat"] = df["family_category"].map(CATEGORY_MAP)
    df["is_de"] = df["cat"].isin(["D", "E"]).astype(int)

    # income level (0–5)
    df["sdd_n"] = df["sdd"].map(SDD_MAP)

    # employment
    df["employed_n"]   = df["employable"].map(EMPLOYABLE_MAP)
    df["unemployed_n"] = df["employable"].map(UNEMPLOYED_MAP).fillna(0).astype(int)

    # credit
    df["have_credit_n"]       = _binary_has(df["have_credit"])
    df["have_delay_credit_n"] = df["have_delay_credit"].map(DELAY_CREDIT_MAP)

    # housing
    df["real_estate_n"]      = df["real_estate"].map(REAL_ESTATE_MAP)
    df["no_housing"]         = (df["real_estate_n"] == 0).astype(int)
    df["commercial_estate_n"] = _binary_has(df["commercial_estate"])
    df["lands_n"]            = _binary_has(df["lands"])
    df["infrastructure_n"]   = df["infrastructure"].map(INFRA_MAP)

    # employment/income assets
    df["business_n"] = df["business"].map(BUSINESS_MAP)
    df["lph_n"]      = df["lph"].map(LPH_MAP)

    # health
    df["med_unattached_n"] = _binary_has(df["med_attach"].str.replace("прикрепленных", "SKIP"))
    # fix: 'неприкрепленных' = bad (1), 'прикрепленных' = good (0)
    df["med_unattached_n"] = df["med_attach"].str.contains("неприкреп", na=False).astype(int)
    df["osms_n"]           = _binary_has(df["osms"])
    df["h_diseases_n"]     = _binary_has(df["h_diseases"])
    df["d_diseases_n"]     = _binary_has(df["d_diseases"])

    # benefits
    df["asp_n"] = df["asp"].str.startswith("Получатели", na=False).astype(int)

    # other flags
    df["disability_adult_n"] = _binary_has(df["disability_adult"])
    df["disability_child_n"] = _binary_has(df["disability_child"])

    return df

