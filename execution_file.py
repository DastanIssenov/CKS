from config import DB_PARAMS, LANG, USE_AI, EXPORT_COLS, OUTPUT_TABLE
import asyncio
from extracting_df import extract
from str_to_int import parse
from analysis import analyze
from ai_recommendations import generate_all

if __name__ == "__main__":
    
    
    # Step 1: Extract data from DB
    df, engine = extract(DB_PARAMS)
    # print(df.head())
    
    
    # Step 2: Parse string columns to numeric
    df = parse(df)
    # print("Parsed columns:", [c for c in df.columns if c.endswith("_n") or c in ["cat","is_de","no_housing","unemployed_n","asp_n"]])


    # Step 3: Analyze and build prompts
    df, analysis = analyze(df)
    # print(f"Total geo units: {len(df)}")
    # print(df.groupby("geo_level")["total_families"].agg(["count","sum"]))

    # Step 4: Generate AI recommendations (or stubs)
    df, results = asyncio.run(generate_all(analysis, lang=LANG, use_ai=USE_AI))
    # print(f"Generated recommendations for {len(results)} geo units")
    # print("\nSample prompt:\n", results[0]["analysis_summary"])
    # print("\nSample recommendation:\n", results[0]["ai_recommendation"])

    export_cols = [c for c in EXPORT_COLS if c in df.columns]
    out = df[export_cols]

    # df["cat_sum"] = df[["cat_A","cat_B","cat_C","cat_D","cat_E"]].sum(axis=1)
    # mismatches = df[df["cat_sum"] != df["total_families"]]
    # if mismatches.empty:
    #     print("✓ All category counts match total_families")
    # else:
    #     print(f"⚠ {len(mismatches)} mismatches in category sums")
    #     print(mismatches[["geo_level","region","total_families","cat_sum"]])


    # parsed_cols = [c for c in df.columns if c.endswith("_n")]
    # null_report = {c: df[c].isna().sum() for c in parsed_cols if df[c].isna().any()}
    # if null_report:
    #     print("Unmapped values per column:")
    #     for col, n in null_report.items():
    #         print(f"  {col}: {n} nulls")
    #         print("  ", df[df[col].isna()][col.replace("_n","")].value_counts().head(3).to_dict())
    # else:
    #     print("✓ No unmapped values")
    
    # load results to SQL
    out.to_sql(
        name=OUTPUT_TABLE.split(".")[-1],
        schema=OUTPUT_TABLE.split(".")[0] if "." in OUTPUT_TABLE else None,
        con=engine,
        if_exists="replace",
        index=False,
    )
    print(f"Loaded to {OUTPUT_TABLE}")