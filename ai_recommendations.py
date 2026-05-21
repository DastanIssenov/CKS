from config import AI_API_KEY, AI_BASE_URL, AI_MODEL, LANG_SYSTEM
import httpx
import pandas as pd

def build_prompt(row: dict) -> str:
    """Format analysis summary dict into a short AI prompt."""
    geo = f"{row.get('region','')} / {row.get('district','')} / {row.get('rural','')}".strip(" /")
    de_pct = row.get("de_pct", 0)
    total  = row.get("total_families", 0)
    risks  = row.get("top_risks", "—")
    score  = row.get("avg_score", "—")

    lines = [
        f"Территория: {geo} (уровень: {row.get('geo_level','?')})",
        f"Всего семей: {total}. Семей D+E: {row.get('de_count',0)} ({de_pct}%). Средний балл: {score}.",
        f"Распределение: A={row.get('cat_A',0)}, B={row.get('cat_B',0)}, C={row.get('cat_C',0)}, D={row.get('cat_D',0)}, E={row.get('cat_E',0)}.",
        f"Топ-риски среди D/E семей: {risks}.",
    ]

    if row.get("de_no_housing_avg") is not None:
        lines.append(f"Без жилья (D/E): {row['de_no_housing_avg']*100:.0f}% | Безработные (D/E): {row.get('de_unemployed_n_avg',0)*100:.0f}%")
    if row.get("de_sdd_n_avg") is not None:
        lines.append(f"Ср. доход (D/E): {row['de_sdd_n_avg']:.2f} ПМ | Получатели АСП (D/E): {row.get('de_asp_n_avg',0)*100:.0f}%")
    if row.get("de_med_unattached_n_avg") is not None:
        lines.append(f"Неприкреп. к медицине (D/E): {row['de_med_unattached_n_avg']*100:.0f}%")

    return "\n".join(lines)


def stub_recommendation(row: dict, lang: str = "ru") -> str:
    """Deterministic placeholder — used when USE_AI is False."""
    geo   = row.get("region", row.get("district", ""))
    de_p  = row.get("de_pct", 0)
    risks = row.get("top_risks", "—")
    if lang == "ru":
        return (f"[STUB] В {geo} доля семей D/E составляет {de_p}%. "
                f"Основные факторы риска: {risks}. "
                f"Рекомендуется целевая работа по выявленным направлениям.")
    if lang == "kk":
        return f"[STUB] {geo} аумағында D/E отбасылары үлесі {de_p}%. Тәуекел факторлары: {risks}."
    return f"[STUB] In {geo}, D/E family share is {de_p}%. Key risks: {risks}."


async def ai_recommendation(prompt: str, lang: str = "ru") -> str:
    system_msg = (
        "Ты аналитик государственных программ Казахстана. "
        "На основе данных о семьях дай краткий анализ и рекомендации для акима: "
        "ключевые проблемы, основные факторы риска, какие меры принять. "
        f"Ответ: 1 абзац, 3-5 предложений. {LANG_SYSTEM[lang]}"
    )
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            AI_BASE_URL,
            json={
                "model": AI_MODEL,
                "messages": [
                    {"role": "system", "content": system_msg},
                    {"role": "user",   "content": prompt},
                ],
            },
            headers={"Authorization": f"Bearer {AI_API_KEY}"},
            timeout=60.0,
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]


async def generate_all(analysis_rows: list[dict], lang: str = "ru", use_ai: bool = False) -> list[dict]:
    results = []
    for row in analysis_rows:
        prompt = build_prompt(row)
        if use_ai:
            try:
                rec = await ai_recommendation(prompt, lang)
                print(rec)
            except Exception as e:
                rec = f"[ERROR: {e}] " + stub_recommendation(row, lang)
        else:
            rec = stub_recommendation(row, lang)        
        results.append({**row, "analysis_summary": prompt, "ai_recommendation": rec})
    return pd.DataFrame(results), results

