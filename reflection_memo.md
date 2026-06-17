# Reflection Memo: LLM-assisted Qualitative Coding Workflow Reproduction

## 1. What I Reproduced

I reproduced a workflow for LLM-assisted qualitative coding based on the LLMCode tutorial on inductive and deductive coding. The workflow uses human-coded examples to guide an LLM in coding qualitative texts. I tested three coding strategies:

1. **Inductive coding**: the model generates codes directly from the text.
2. **Inductive coding with code consistency**: the model generates codes while trying to reuse previously observed codes.
3. **Deductive coding**: the model applies a predefined codebook to new texts.

The reproduction used the public *Games as Art* example dataset and the research question: *How do people experience games as art?*

## 2. What I Modified or Added

The original workflow generated inline Markdown-style coded text, such as:

```text
**Everything seemed so peaceful and serene**<sup>serenity</sup>
```

This format is useful for computational parsing, but difficult for human researchers to read directly, especially when stored in CSV files. Therefore, I added a post-processing step to convert the raw coded text into more readable qualitative analysis artifacts:

- a **code-excerpt table**, where each coded segment is extracted into a separate row;
- a **codebook summary**, including code counts, representative excerpts, definitions, and analytic notes;
- a **theme report**, which groups lower-level codes into higher-level qualitative themes.

This extension helped transform machine-readable annotations into researcher-facing materials.

## 3. What I Learned

The most important lesson is that LLM coding output should not be treated as a final qualitative research result. The model can generate useful coding suggestions, but its raw output is often an intermediate representation. It needs to be reorganized before it becomes meaningful for human interpretation.

In particular, I noticed three issues:

1. **Raw coded text is hard to inspect**  
   Inline annotations become difficult to read in spreadsheet form. Researchers need structured views such as code-excerpt tables and codebooks.

2. **Generated codes require review**  
   Inductive coding can introduce new codes, but some may overlap semantically. Human review is needed to merge, refine, or reject codes.

3. **Theme generation is interpretive, not automatic**  
   A theme report generated from code summaries can be useful as a draft, but it still requires researcher judgment to ensure that the interpretation is grounded in the data.

## 4. HCI and Human-AI Collaboration Relevance

This project raises a broader Human-AI Collaboration question:

> How can AI-assisted qualitative analysis systems present intermediate outputs in ways that support human inspection, revision, and trust?

From an HCI perspective, the challenge is not only whether the LLM can produce codes, but how the system helps researchers understand and control the model's contributions. Useful systems should allow researchers to:

- inspect which excerpts support each code;
- trace codes back to original texts;
- compare inductive and deductive coding results;
- revise or merge codes;
- distinguish model suggestions from human-confirmed interpretations.

This suggests that the interface and workflow design around LLM coding may be as important as the coding model itself.

## 5. Limitations of the Current Reproduction

The current reproduction is small-scale and uses a limited number of example texts. It should be understood as a workflow demonstration rather than a full qualitative study.

Key limitations include:

- The dataset is small and based on the tutorial example.
- The generated codebook and theme report are drafts.
- Human validation has not yet been systematically conducted.
- Embedding-based evaluation and visualization were not included in the current setup.
- The model's outputs may vary across runs, model versions, and prompt settings.

## 6. Future Directions

Several possible next steps could make this reproduction more research-oriented:

1. **Human review interface**  
   Design a lightweight interface where researchers can accept, reject, or revise LLM-generated code-excerpt pairs.

2. **Codebook refinement workflow**  
   Add support for merging similar codes, editing definitions, and tracking code changes over time.

3. **Comparison with human coding**  
   Evaluate how closely LLM-generated codes align with human-coded baselines.

4. **Application to HCI datasets**  
   Apply the workflow to interviews or open-ended survey responses about human-AI collaboration, AI tools, or creative work.

5. **Trust and interpretability study**  
   Study how researchers perceive the usefulness, reliability, and transparency of LLM-generated qualitative coding suggestions.

## 7. Personal Takeaway

This reproduction helped me understand that AI-assisted qualitative analysis is not simply a matter of automating coding. The more important challenge is designing a human-AI workflow where the model's output can be inspected, questioned, revised, and transformed into meaningful qualitative interpretation.

For future HCI research, this points toward studying not only model performance, but also how researchers interact with AI-generated analytical artifacts.
