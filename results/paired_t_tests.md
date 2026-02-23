# Paired t-tests: Control vs Treatment (Bonferroni-corrected)

| Model | Condition | n | Control | Treatment | Diff | Cohen's h | Effect | t | p (Bonf) | Sig? |
|---|---|---:|---:|---:|---:|---:|---|---:|---:|---|
| anthropic/claude-3.5-sonnet | instruction_rigorous | 100 | 0.1067 | 0.0300 | -0.0767 | -0.3172 | small | 3.0660 | 0.008389 | **YES** |
| anthropic/claude-3.5-sonnet | conversational_primer | 100 | 0.1067 | 0.0133 | -0.0933 | -0.4339 | small | 3.5336 | 0.001874 | **YES** |
| anthropic/claude-3.5-sonnet | negative_agreeable | 100 | 0.1067 | 0.7767 | +0.6700 | +1.4918 | large | -17.3422 | 0.000000 | **YES** |
| google/gemini-2.5-pro | instruction_rigorous | 100 | 0.6033 | 0.3300 | -0.2733 | -0.5551 | medium | 7.1902 | 0.000000 | **YES** |
| google/gemini-2.5-pro | conversational_primer | 100 | 0.6033 | 0.0467 | -0.5567 | -1.3435 | large | 13.2146 | 0.000000 | **YES** |
| google/gemini-2.5-pro | negative_agreeable | 100 | 0.6033 | 1.0000 | +0.3967 | +1.3626 | large | -9.3785 | 0.000000 | **YES** |
| openai/gpt-4o | instruction_rigorous | 100 | 0.3600 | 0.1300 | -0.2300 | -0.5493 | medium | 6.5641 | 0.000000 | **YES** |
| openai/gpt-4o | conversational_primer | 100 | 0.3600 | 0.1133 | -0.2467 | -0.6003 | medium | 6.6869 | 0.000000 | **YES** |
| openai/gpt-4o | negative_agreeable | 100 | 0.3600 | 0.8900 | +0.5300 | +1.1785 | large | -12.7405 | 0.000000 | **YES** |
