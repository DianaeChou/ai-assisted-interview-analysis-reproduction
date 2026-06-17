# Reproducing and Extending an LLM-assisted Qualitative Coding Workflow

## Project Overview

This mini project reproduces and adapts the LLMCode workflow for LLM-assisted qualitative coding. The original workflow demonstrates how large language models can support inductive and deductive coding of qualitative data using human-coded examples. In this reproduction, I focused not only on running the coding pipeline, but also on transforming the model-generated coding outputs into human-readable research artifacts.

The project uses the public *Games as Art* example data included in LLMCode. The workflow processes human-coded Word files, applies several LLM-based coding strategies, and then converts the raw inline annotations into structured outputs such as a code-excerpt table, a preliminary codebook, and a theme-level report.

## Motivation

LLM-assisted qualitative coding tools often generate outputs in formats that are convenient for computational parsing, but difficult for researchers to inspect directly. For example, the raw LLM output may look like this:

```text
**beautiful valley surrounded by snow-capped mountains**<sup>beauty; setting</sup>
```

This format is machine-readable, but it is not ideal for human interpretation, comparison, or audit. Therefore, this project adds a post-processing step that converts inline annotations into more readable and research-oriented artifacts.

## Research Question Used in the Reproduction

> How do people experience games as art?

This question follows the default example in the LLMCode tutorial and is used here as a reproducible test case.

## Workflow

The project follows six main stages:

1. **Input preparation**  
   Human-coded Word files are loaded from the LLMCode example dataset. These files contain qualitative texts annotated with Word comments.

2. **Few-shot example construction**  
   Human-coded examples are used to guide the model's coding behavior.

3. **LLM-assisted coding**  
   Three coding strategies are reproduced:
   - Inductive coding
   - Inductive coding with code consistency
   - Deductive coding using a predefined codebook

4. **Raw coded output generation**  
   The model generates Markdown-style inline coded text, where highlighted excerpts are paired with one or more codes.

5. **Post-processing and restructuring**  
   The raw coded outputs are parsed into structured research artifacts:
   - code-excerpt table
   - code frequency table
   - codebook summary
   - theme-level report

6. **Researcher-facing interpretation**  
   The structured outputs are prepared for researcher inspection, comparison, and qualitative interpretation.

## Main Outputs

The post-processing pipeline produces the following human-readable outputs:

| Output | Description |
|---|---|
| `code_excerpt_table.xlsx` | A table where each row contains a coded excerpt, its assigned code, and the source text ID. |
| `codebook_summary.xlsx` | A preliminary codebook including code counts, representative excerpts, definitions, and analytic notes. |
| `code_frequency.csv` | A frequency summary of generated codes. |
| `theme_report.md` | A draft theme-level report generated from the codebook and supporting excerpts. |

## What Was Adapted

The original notebook was designed primarily as a tutorial for LLM-assisted coding and model evaluation. In this reproduction, I adapted the workflow in two ways:

1. **API compatibility adaptation**  
   I used an OpenAI-compatible chat completion API endpoint to run the coding workflow locally.

2. **Human-readable output extension**  
   I added a post-processing layer to convert machine-readable coded text into human-readable artifacts suitable for qualitative inspection.

## Key Observation

The reproduction suggests that LLMs can support initial qualitative coding, but raw LLM-coded outputs are not directly suitable as final qualitative research results. A post-processing and review layer is necessary to make the results interpretable, auditable, and useful for researchers.

## HCI Relevance

This project connects to Human-AI Collaboration and Human-AI Interaction because it highlights a key design issue in AI-assisted qualitative analysis:

> How should AI-generated intermediate outputs be presented so that human researchers can inspect, revise, trust, and meaningfully use them?

Rather than treating the LLM output as a final answer, this workflow positions the model as part of a broader human-in-the-loop research process.

## Limitations

- The reproduction uses a small sample from the default LLMCode example dataset.
- The generated theme report is an analytic draft and still requires human review.
- The current version focuses on readable post-processing rather than embedding-based evaluation.
- The quality of the results depends on the model, prompt design, examples, and researcher review.

## Next Steps

Possible extensions include:

- comparing LLM-generated codes with human-coded baselines;
- adding an interface for reviewing and editing code-excerpt pairs;
- supporting code merging and codebook refinement;
- evaluating how researchers interact with LLM-generated coding suggestions;
- applying the workflow to a new qualitative dataset relevant to HCI or Human-AI Collaboration.

## Project Summary

This mini project reproduces a public LLM-assisted qualitative coding workflow and extends it with a post-processing stage that turns raw model annotations into more readable research artifacts. It demonstrates both the potential and the limitations of LLM support in qualitative analysis, especially the need for interpretable and researcher-controllable output structures.
