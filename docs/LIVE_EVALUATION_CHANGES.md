# Live evaluation changes and disclosure

The 30 synthetic reference annotations predate live calls. The initial live run is preserved in evaluation/results/initial-live, including per-case responses, timings, summary metrics and the initial application modules.

After inspecting the initial run, prompts were updated to request atomic quotations, explicit scope, separate audience/platform/ownership decisions, and consistent exclusion polarity. This is tuning against the evaluation dataset. The rerun measures these corrections on familiar cases and cannot establish performance on unseen requests.

Gemini's live API rejected the initial bounded schema as too complex. The provider schema now strips string and array size bounds and titles. Full constraints remain in Pydantic validation. Groq output budgets were reduced and its GPT-OSS reasoning effort set to low. Rate-limit errors now receive a bounded delay and a public-safe explanation. These adapter changes preserve the architecture.

The original category-and-token matcher is retained for comparable extraction metrics. Failed AI cases count as zero extracted items and keep their reference items in the recall denominator. Availability and latency are reported separately. Exact quote validity checks every returned source span. Unsupported confirmed count requires a separate review of claim meaning against source, including any confirmed item missed by the matcher.
