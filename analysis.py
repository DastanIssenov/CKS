import pandas as pd
from config import FOCUS, RISK_COLS

def analyze_group(grp: pd.DataFrame, geo_keys: dict) -> dict:
    """Compute summary stats for one geo unit."""
    total = len(grp)
    de    = grp[grp["is_de"] == 1]
    abc   = grp[grp["is_de"] == 0]

    # category distribution
    cat_counts = grp["cat"].value_counts().to_dict()
    cat_pct    = (grp["cat"].value_counts(normalize=True) * 100).round(1).to_dict()

    result = {
        **geo_keys,
        "total_families": total,
        "de_count":  len(de),
        "de_pct":    round(len(de) / total * 100, 1) if total else 0,
        "avg_score": round(grp["score"].mean(), 1) if "score" in grp else None,
        "cat_A": cat_counts.get("A", 0), "cat_A_pct": cat_pct.get("A", 0),
        "cat_B": cat_counts.get("B", 0), "cat_B_pct": cat_pct.get("B", 0),
        "cat_C": cat_counts.get("C", 0), "cat_C_pct": cat_pct.get("C", 0),
        "cat_D": cat_counts.get("D", 0), "cat_D_pct": cat_pct.get("D", 0),
        "cat_E": cat_counts.get("E", 0), "cat_E_pct": cat_pct.get("E", 0),
    }

    all_indicators = [c for cols in FOCUS.values() for c in cols]

    # per area stats for DE families
    for area, cols in FOCUS.items():
        for col in cols:
            if col in de.columns and len(de):
                result[f"de_{col}_avg"] = round(de[col].mean(), 3)
            if col in abc.columns and len(abc):
                result[f"abc_{col}_avg"] = round(abc[col].mean(), 3)

    # top 3 risk factors among DE families (highest risk-col averages)
    risk_avgs = {}
    for col in all_indicators:
        if col in RISK_COLS and col in de.columns and len(de):
            risk_avgs[col] = de[col].mean()
    top_risks = sorted(risk_avgs, key=risk_avgs.get, reverse=True)[:3]
    result["top_risks"] = ", ".join(top_risks)

    return result


def analyze(df: pd.DataFrame) -> list[dict]:
    rows = []

    # Oblast level (kato_2)
    for kato2, g2 in df.groupby("kato_2"):
        region = g2["region"].mode().iloc[0] if len(g2) else ""
        rows.append(analyze_group(g2, {
            "kato_2": kato2, "kato_4": "", "kato_6": "",
            "geo_level": "oblast", "region": region, "district": "", "rural": "",
        }))

    # Rayon level (kato_4)
    for (kato2, kato4), g4 in df.groupby(["kato_2", "kato_4"]):
        region   = g4["region"].mode().iloc[0]   if len(g4) else ""
        district = g4["district"].mode().iloc[0] if len(g4) else ""
        rows.append(analyze_group(g4, {
            "kato_2": kato2, "kato_4": kato4, "kato_6": "",
            "geo_level": "rayon", "region": region, "district": district, "rural": "",
        }))

    # Selo level (kato_6) — only where it exists
    df6 = df[df["kato_6"].notna() & (df["kato_6"] != "")]
    for (kato2, kato4, kato6), g6 in df6.groupby(["kato_2", "kato_4", "kato_6"]):
        region   = g6["region"].mode().iloc[0]   if len(g6) else ""
        district = g6["district"].mode().iloc[0] if len(g6) else ""
        rural    = g6["rural"].mode().iloc[0]    if len(g6) and g6["rural"].notna().any() else ""
        rows.append(analyze_group(g6, {
            "kato_2": kato2, "kato_4": kato4, "kato_6": kato6,
            "geo_level": "selo", "region": region, "district": district, "rural": rural,
        }))

    return pd.DataFrame(rows), rows

