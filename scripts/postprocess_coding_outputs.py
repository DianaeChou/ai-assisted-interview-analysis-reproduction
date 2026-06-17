# ============================================================
# Postprocess LLM qualitative coding outputs
# Convert coded_text CSV into:
# 1. code_excerpt_table.xlsx
# 2. codebook_summary.xlsx
# 3. theme_report.md
# ============================================================

import os
import re
from pathlib import Path
from collections import Counter, defaultdict

import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI


# ============================================================
# 1. Settings
# ============================================================

INPUT_CSV = "coding_output_clean/coded_texts_inductive_with_code_consistency.csv"

OUTPUT_DIR = "coding_postprocessed"
CODE_EXCERPT_XLSX = f"{OUTPUT_DIR}/code_excerpt_table.xlsx"
CODEBOOK_XLSX = f"{OUTPUT_DIR}/codebook_summary.xlsx"
THEME_REPORT_MD = f"{OUTPUT_DIR}/theme_report.md"

RESEARCH_QUESTION = "How do people experience games as art?"

USE_LLM_FOR_CODEBOOK_AND_THEMES = True


# ============================================================
# 2. Load API config
# ============================================================

load_dotenv(".env", override=True)

api_key = os.getenv("OPENAI_API_KEY")
base_url = os.getenv("OPENAI_BASE_URL")
model = os.getenv("OPENAI_MODEL", "gpt-5.4-mini")

if USE_LLM_FOR_CODEBOOK_AND_THEMES:
    if not api_key:
        raise ValueError("OPENAI_API_KEY is missing in .env")
    if not base_url:
        raise ValueError("OPENAI_BASE_URL is missing in .env")

    client = OpenAI(
        api_key=api_key,
        base_url=base_url
    )


def query_llm(prompt, temperature=0.2, max_tokens=3000):
    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an expert qualitative researcher. "
                    "You help convert coded qualitative data into readable research outputs. "
                    "Be careful, transparent, and evidence-based."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=temperature,
        max_tokens=max_tokens
    )
    return response.choices[0].message.content.strip()


# ============================================================
# 3. Parse coded_text format
# ============================================================

def parse_coded_text(coded_text):
    """
    Parse Markdown-style coded text:
    **excerpt**<sup>code1; code2</sup>

    Returns:
    list of dicts:
    [
        {"excerpt": "...", "code": "..."},
        ...
    ]
    """

    if not isinstance(coded_text, str):
        return []

    pattern = r"\*\*(.*?)\*\*<sup>(.*?)</sup>"
    matches = re.findall(pattern, coded_text, flags=re.DOTALL)

    rows = []

    for excerpt, codes_str in matches:
        excerpt = excerpt.strip()
        codes = [c.strip() for c in codes_str.split(";") if c.strip()]

        for code in codes:
            rows.append({
                "excerpt": excerpt,
                "code": code
            })

    return rows


def shorten_text(text, max_len=280):
    if not isinstance(text, str):
        return ""
    text = text.replace("\n", " ").strip()
    if len(text) <= max_len:
        return text
    return text[:max_len] + "..."


# ============================================================
# 4. Build code-excerpt table
# ============================================================

os.makedirs(OUTPUT_DIR, exist_ok=True)

df = pd.read_csv(INPUT_CSV)

required_cols = {"text", "coded_text"}
missing = required_cols - set(df.columns)

if missing:
    raise ValueError(f"Missing required columns in CSV: {missing}")

excerpt_rows = []

for idx, row in df.iterrows():
    text_id = idx + 1
    full_text = row["text"]
    coded_text = row["coded_text"]

    parsed = parse_coded_text(coded_text)

    for item in parsed:
        excerpt_rows.append({
            "text_id": text_id,
            "code": item["code"],
            "excerpt": item["excerpt"],
            "full_text": full_text,
            "coded_text": coded_text
        })

df_excerpt = pd.DataFrame(excerpt_rows)

if df_excerpt.empty:
    raise ValueError(
        "No coded excerpts found. Please check whether coded_text uses the format "
        "**excerpt**<sup>code</sup>."
    )

df_excerpt = df_excerpt.sort_values(["code", "text_id"]).reset_index(drop=True)

df_excerpt.to_excel(CODE_EXCERPT_XLSX, index=False)

print(f"Saved code-excerpt table: {CODE_EXCERPT_XLSX}")


# ============================================================
# 5. Build codebook summary
# ============================================================

codebook_rows = []

for code, group in df_excerpt.groupby("code"):
    excerpts = group["excerpt"].tolist()
    text_ids = sorted(group["text_id"].unique().tolist())

    representative_excerpts = excerpts[:3]

    codebook_rows.append({
        "code": code,
        "count": len(group),
        "text_ids": ", ".join(map(str, text_ids)),
        "representative_excerpt_1": representative_excerpts[0] if len(representative_excerpts) > 0 else "",
        "representative_excerpt_2": representative_excerpts[1] if len(representative_excerpts) > 1 else "",
        "representative_excerpt_3": representative_excerpts[2] if len(representative_excerpts) > 2 else "",
        "definition": "",
        "analytic_note": ""
    })

df_codebook = pd.DataFrame(codebook_rows)
df_codebook = df_codebook.sort_values("count", ascending=False).reset_index(drop=True)


# ============================================================
# 6. Ask LLM to draft code definitions
# ============================================================

if USE_LLM_FOR_CODEBOOK_AND_THEMES:
    print("Generating code definitions with LLM...")

    updated_rows = []

    for _, row in df_codebook.iterrows():
        code = row["code"]

        excerpts_for_code = df_excerpt[df_excerpt["code"] == code]["excerpt"].tolist()
        excerpt_text = "\n".join([f"- {e}" for e in excerpts_for_code[:8]])

        prompt = f"""
Research question:
{RESEARCH_QUESTION}

You are given a qualitative code and example excerpts assigned to this code.

Code:
{code}

Example excerpts:
{excerpt_text}

Please write:
1. A concise definition of this code.
2. A short analytic note explaining what this code captures in the context of the research question.

Output format:
Definition: ...
Analytic note: ...
"""

        result = query_llm(prompt, temperature=0.2, max_tokens=800)

        definition = ""
        analytic_note = ""

        for line in result.splitlines():
            if line.lower().startswith("definition:"):
                definition = line.split(":", 1)[1].strip()
            elif line.lower().startswith("analytic note:"):
                analytic_note = line.split(":", 1)[1].strip()

        if not definition:
            definition = result.strip()

        row_dict = row.to_dict()
        row_dict["definition"] = definition
        row_dict["analytic_note"] = analytic_note
        updated_rows.append(row_dict)

    df_codebook = pd.DataFrame(updated_rows)


df_codebook.to_excel(CODEBOOK_XLSX, index=False)

print(f"Saved codebook summary: {CODEBOOK_XLSX}")


# ============================================================
# 7. Generate theme report
# ============================================================

if USE_LLM_FOR_CODEBOOK_AND_THEMES:
    print("Generating theme report with LLM...")

    # Prepare compact evidence for theme generation
    code_summaries = []

    for _, row in df_codebook.iterrows():
        code_summaries.append(
            f"Code: {row['code']}\n"
            f"Count: {row['count']}\n"
            f"Definition: {row['definition']}\n"
            f"Representative excerpts:\n"
            f"- {row['representative_excerpt_1']}\n"
            f"- {row['representative_excerpt_2']}\n"
            f"- {row['representative_excerpt_3']}\n"
        )

    code_summary_text = "\n\n".join(code_summaries)

    prompt = f"""
Research question:
{RESEARCH_QUESTION}

You are given a set of qualitative codes, their definitions, counts, and representative excerpts.

Your task:
Generate a readable qualitative theme report.

Requirements:
- Create 3 to 5 higher-level themes.
- For each theme, include:
  1. Theme title
  2. Analytic interpretation
  3. Related codes
  4. Representative excerpts
  5. A short note on how this theme answers the research question
- Do not invent evidence that is not present in the excerpts.
- Be cautious and interpretive, not overclaiming.
- Write in clear academic English.

Data:
{code_summary_text}
"""

    theme_report = query_llm(prompt, temperature=0.2, max_tokens=4000)

    with open(THEME_REPORT_MD, "w", encoding="utf-8") as f:
        f.write("# Theme Report\n\n")
        f.write(f"Research question: {RESEARCH_QUESTION}\n\n")
        f.write(f"Source file: {INPUT_CSV}\n\n")
        f.write(theme_report)

    print(f"Saved theme report: {THEME_REPORT_MD}")

else:
    with open(THEME_REPORT_MD, "w", encoding="utf-8") as f:
        f.write("# Theme Report\n\n")
        f.write("LLM theme generation was disabled.\n")

    print(f"Saved placeholder theme report: {THEME_REPORT_MD}")


# ============================================================
# 8. Save a simple frequency table
# ============================================================

frequency_csv = f"{OUTPUT_DIR}/code_frequency.csv"

df_freq = (
    df_excerpt
    .groupby("code")
    .size()
    .reset_index(name="count")
    .sort_values("count", ascending=False)
)

df_freq.to_csv(frequency_csv, index=False)

print(f"Saved code frequency table: {frequency_csv}")


# ============================================================
# 9. Done
# ============================================================

print("\nPostprocessing complete.")
print(f"Output folder: {OUTPUT_DIR}")