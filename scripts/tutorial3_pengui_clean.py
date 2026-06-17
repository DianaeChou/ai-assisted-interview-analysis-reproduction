# ============================================================
# Clean local version of Tutorial 3: Inductive and deductive coding
# For Pengui API + LLMCode local reproduction
# ============================================================

import os
import random
import zipfile
from pathlib import Path
from collections import Counter

import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

import llmcode


# ============================================================
# 1. Basic settings
# ============================================================

research_question = "How do people experience games as art?"

examples_file = "test_data/games_as_art/bopp_test_examples.docx"
input_file = "test_data/games_as_art/bopp_test_input.docx"

max_number_of_texts = 3
number_of_examples = -1

output_dir = "coding_output_clean"


# ============================================================
# 2. Load .env and initialize API client
# ============================================================

env_path = Path(".env")

if not env_path.exists():
    raise FileNotFoundError(
        "Cannot find .env in current folder. Please put .env inside LLMCode folder.\n"
        "Required format:\n"
        "OPENAI_API_KEY=your_key\n"
        "OPENAI_BASE_URL=https://api.penguinsaichat.dpdns.org/v1\n"
        "OPENAI_MODEL=gpt-5.4-mini"
    )

load_dotenv(env_path, override=True)

api_key = os.getenv("OPENAI_API_KEY")
base_url = os.getenv("OPENAI_BASE_URL")
gpt_model = os.getenv("OPENAI_MODEL", "gpt-5.4-mini")

if not api_key:
    raise ValueError("OPENAI_API_KEY is missing in .env")

if not base_url:
    raise ValueError("OPENAI_BASE_URL is missing in .env")

client = OpenAI(
    api_key=api_key,
    base_url=base_url
)

print("API key loaded:", api_key is not None)
print("Base URL:", base_url)
print("Model:", gpt_model)


# ============================================================
# 3. LLM helper
# ============================================================

def query_chat(prompt, temperature=0.2, max_tokens=2500):
    """
    Directly call Pengui through OpenAI-compatible Chat Completions API.
    This avoids LLMCode's old completions endpoint.
    """
    response = client.chat.completions.create(
        model=gpt_model,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an expert qualitative researcher. "
                    "You strictly preserve the original text when coding."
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
# 4. Load Word data through LLMCode
# ============================================================

print("\nCurrent working directory:", os.getcwd())
print("Examples file:", examples_file)
print("Input file:", input_file)

if not os.path.exists(examples_file):
    raise FileNotFoundError(f"Cannot find examples_file: {examples_file}")

if not os.path.exists(input_file):
    raise FileNotFoundError(f"Cannot find input_file: {input_file}")

df_examples = llmcode.open_docx_and_process_codes(examples_file)
df_input = llmcode.open_docx_and_process_codes(input_file)

for df in [df_examples, df_input]:
    df["text"] = df["text"].str.strip()
    df["coded_text"] = df["coded_text"].str.strip()

df_input = df_input.head(max_number_of_texts)

if number_of_examples == -1:
    number_of_examples = len(df_examples)

if number_of_examples > len(df_examples):
    raise ValueError(f"number_of_examples cannot exceed {len(df_examples)}")

few_shot_examples = df_examples.sample(n=number_of_examples, random_state=42).reset_index(drop=True)
df_human = pd.concat([df_examples, df_input]).reset_index(drop=True)

print(f"\nUsing {len(few_shot_examples)} few-shot examples.")
print(f"Using {len(df_input)} input texts.")


# ============================================================
# 5. Prompt builders
# ============================================================

def build_few_shot_section(few_shot_df):
    sections = []

    for i, row in few_shot_df.iterrows():
        sections.append(
            f"EXAMPLE {i + 1} INPUT:\n"
            f"{row['text']}\n\n"
            f"EXAMPLE {i + 1} OUTPUT:\n"
            f"{row['coded_text']}"
        )

    return "\n\n".join(sections)


def build_inductive_prompt(text, few_shot_df, research_question):
    few_shot_section = build_few_shot_section(few_shot_df)

    prompt = f"""
You are an expert qualitative researcher conducting a research project.

Research question:
{research_question}

Task:
Code the actual input inductively.

Coding requirements:
- Repeat the original text exactly.
- Highlight coded statements by surrounding them with double asterisks.
- Put code labels immediately after the highlighted statement inside <sup></sup>.
- If one highlight has multiple codes, separate them using semicolons.
- Preserve the original wording, spelling, punctuation, and formatting.
- Do not rewrite the participant's text.
- Do not add explanations outside the coded text.
- Ignore text that is not insightful with regards to the research question.

Output format example:
This game has **beautiful music**<sup>audio</sup> and **strong emotional impact**<sup>emotional response</sup>.

Few-shot examples:

{few_shot_section}

ACTUAL INPUT:
{text}

Return only the coded version of ACTUAL INPUT.
"""
    return prompt.strip()


def build_consistency_prompt(text, few_shot_df, research_question, existing_codes):
    few_shot_section = build_few_shot_section(few_shot_df)

    existing_code_text = "\n".join([f"- {code}" for code in sorted(existing_codes)])

    prompt = f"""
You are an expert qualitative researcher conducting a research project.

Research question:
{research_question}

Task:
Code the actual input inductively, while maintaining code consistency.

Coding requirements:
- Repeat the original text exactly.
- Highlight coded statements by surrounding them with double asterisks.
- Put code labels immediately after the highlighted statement inside <sup></sup>.
- If one highlight has multiple codes, separate them using semicolons.
- Preserve the original wording, spelling, punctuation, and formatting.
- Do not rewrite the participant's text.
- Do not add explanations outside the coded text.
- Ignore text that is not insightful with regards to the research question.
- Prefer reusing existing codes when they fit.
- Create a new code only when none of the existing codes captures the meaning.

Existing codes:
{existing_code_text}

Few-shot examples:

{few_shot_section}

ACTUAL INPUT:
{text}

Return only the coded version of ACTUAL INPUT.
"""
    return prompt.strip()


def build_deductive_prompt(text, few_shot_df, research_question, codebook):
    few_shot_section = build_few_shot_section(few_shot_df)

    codebook_text = "\n".join([f"- {code}" for code in sorted(codebook)])

    prompt = f"""
You are an expert qualitative researcher conducting a research project.

Research question:
{research_question}

Task:
Code the actual input deductively using only the provided codebook.

Coding requirements:
- Repeat the original text exactly.
- Highlight coded statements by surrounding them with double asterisks.
- Put code labels immediately after the highlighted statement inside <sup></sup>.
- If one highlight has multiple codes, separate them using semicolons.
- Preserve the original wording, spelling, punctuation, and formatting.
- Do not rewrite the participant's text.
- Do not add explanations outside the coded text.
- Ignore text that is not insightful with regards to the research question.
- Use only codes from the provided codebook.
- Do not invent new codes.

Codebook:
{codebook_text}

Few-shot examples:

{few_shot_section}

ACTUAL INPUT:
{text}

Return only the coded version of ACTUAL INPUT.
"""
    return prompt.strip()


# ============================================================
# 6. Utility functions
# ============================================================

def extract_codes_from_coded_text(coded_text):
    codes = []
    try:
        parsed = llmcode.parse_codes(coded_text)
        for _, code in parsed:
            codes.append(code.strip())
    except Exception:
        pass
    return codes


def get_code_counts(coded_texts):
    all_codes = []

    for coded_text in coded_texts:
        all_codes.extend(extract_codes_from_coded_text(coded_text))

    return Counter(all_codes)


def print_code_counts(title, coded_texts):
    counts = get_code_counts(coded_texts)

    print(f"\n{title}")
    print("-" * len(title))

    if not counts:
        print("No codes found.")
        return

    for code, count in counts.most_common():
        print(f"{code}: {count}")


def save_outputs(method_name, input_texts, coded_texts):
    os.makedirs(output_dir, exist_ok=True)

    df_out = pd.DataFrame({
        "text": input_texts,
        "coded_text": coded_texts
    })

    filename = method_name.lower().replace(" ", "_")
    path = os.path.join(output_dir, f"coded_texts_{filename}.csv")

    df_out.to_csv(path, index=False)
    print("Saved:", path)


# ============================================================
# 7. Show human code distribution
# ============================================================

human_counts = get_code_counts(df_human["coded_text"].tolist())

print("\nHuman code counts")
print("-----------------")
for code, count in human_counts.most_common():
    print(f"{code}: {count}")


# ============================================================
# 8. Simple API test with qualitative coding prompt
# ============================================================

print("\nRunning simple prompt-only coding example...")

test_text = (
    "I was playing the Legend of Zelda: Breath of the Wild in a sad day. "
    "A sunset on a perfect landscape between two biomes almost made me cry. "
    "It was PERFECT."
)

test_prompt = build_inductive_prompt(
    text=test_text,
    few_shot_df=few_shot_examples.head(2),
    research_question=research_question
)

test_response = query_chat(test_prompt)

print("\nSimple coding result:")
print(test_response)


# ============================================================
# 9. Inductive coding
# ============================================================

print("\nRunning inductive coding...")

coded_texts_inductive = []

for i, text in enumerate(df_input["text"].tolist(), start=1):
    print(f"Inductive coding text {i}/{len(df_input)}")

    prompt = build_inductive_prompt(
        text=text,
        few_shot_df=few_shot_examples,
        research_question=research_question
    )

    coded_text = query_chat(prompt)
    coded_texts_inductive.append(coded_text)

print("\nInductive coding complete.")

for i, coded_text in enumerate(coded_texts_inductive, start=1):
    print(f"\n--- Inductive coded text {i} ---")
    print(coded_text)

print_code_counts("LLM-generated inductive code counts", coded_texts_inductive)
save_outputs("Inductive", df_input["text"].tolist(), coded_texts_inductive)


# ============================================================
# 10. Inductive coding with code consistency
# ============================================================

print("\nRunning inductive coding with code consistency...")

coded_texts_consistent = []
existing_codes = set()

# Initialize existing codes with few-shot example codes
for coded_text in few_shot_examples["coded_text"].tolist():
    existing_codes.update(extract_codes_from_coded_text(coded_text))

for i, text in enumerate(df_input["text"].tolist(), start=1):
    print(f"Consistent inductive coding text {i}/{len(df_input)}")

    prompt = build_consistency_prompt(
        text=text,
        few_shot_df=few_shot_examples,
        research_question=research_question,
        existing_codes=existing_codes
    )

    coded_text = query_chat(prompt)
    coded_texts_consistent.append(coded_text)

    new_codes = extract_codes_from_coded_text(coded_text)
    existing_codes.update(new_codes)

print("\nInductive coding with consistency complete.")

for i, coded_text in enumerate(coded_texts_consistent, start=1):
    print(f"\n--- Consistent inductive coded text {i} ---")
    print(coded_text)

print_code_counts("LLM-generated consistent inductive code counts", coded_texts_consistent)
save_outputs("Inductive with code consistency", df_input["text"].tolist(), coded_texts_consistent)


# ============================================================
# 11. Deductive coding
# ============================================================

print("\nRunning deductive coding...")

# Build codebook from all human-coded examples and coded input
codebook = set()

for coded_text in df_human["coded_text"].tolist():
    codebook.update(extract_codes_from_coded_text(coded_text))

print("\nCodebook")
print("--------")
for code in sorted(codebook):
    print(f"- {code}")

coded_texts_deductive = []

for i, text in enumerate(df_input["text"].tolist(), start=1):
    print(f"Deductive coding text {i}/{len(df_input)}")

    prompt = build_deductive_prompt(
        text=text,
        few_shot_df=few_shot_examples,
        research_question=research_question,
        codebook=codebook
    )

    coded_text = query_chat(prompt)
    coded_texts_deductive.append(coded_text)

print("\nDeductive coding complete.")

for i, coded_text in enumerate(coded_texts_deductive, start=1):
    print(f"\n--- Deductive coded text {i} ---")
    print(coded_text)

print_code_counts("LLM-generated deductive code counts", coded_texts_deductive)
save_outputs("Deductive", df_input["text"].tolist(), coded_texts_deductive)


# ============================================================
# 12. Save summary and zip outputs
# ============================================================

summary_path = os.path.join(output_dir, "summary.txt")

with open(summary_path, "w", encoding="utf-8") as f:
    f.write("Clean Tutorial 3 Pengui Run Summary\n")
    f.write("===================================\n\n")
    f.write(f"Research question: {research_question}\n")
    f.write(f"Model: {gpt_model}\n")
    f.write(f"Examples file: {examples_file}\n")
    f.write(f"Input file: {input_file}\n")
    f.write(f"Number of few-shot examples: {len(few_shot_examples)}\n")
    f.write(f"Number of input texts: {len(df_input)}\n\n")

    f.write("Human code counts:\n")
    for code, count in human_counts.most_common():
        f.write(f"{code}: {count}\n")

    f.write("\nInductive code counts:\n")
    for code, count in get_code_counts(coded_texts_inductive).most_common():
        f.write(f"{code}: {count}\n")

    f.write("\nConsistent inductive code counts:\n")
    for code, count in get_code_counts(coded_texts_consistent).most_common():
        f.write(f"{code}: {count}\n")

    f.write("\nDeductive code counts:\n")
    for code, count in get_code_counts(coded_texts_deductive).most_common():
        f.write(f"{code}: {count}\n")

print("Saved:", summary_path)

zip_file = f"{output_dir}.zip"

with zipfile.ZipFile(zip_file, "w", zipfile.ZIP_DEFLATED) as zipf:
    for root, dirs, files in os.walk(output_dir):
        for file in files:
            file_path = os.path.join(root, file)
            zipf.write(file_path, arcname=os.path.relpath(file_path, start="."))

print("\nZip file saved locally:", zip_file)
print("All done.")