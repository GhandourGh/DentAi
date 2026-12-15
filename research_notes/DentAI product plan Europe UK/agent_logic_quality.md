# Agent logic, knowledge, and staff-operations/quality tooling for a production AI receptionist (voice + web chat)

Research date: 2026-12-07. Labels used: **[Documented]** = vendor/official docs or pricing page; **[Vendor claim]** = vendor marketing or vendor-authored comparison; **[Independent]** = peer-reviewed / academic / third party with no stake; **[Inference]** = my reasoning from cited facts. Prices are USD, standard tier, per 1M tokens unless stated.

## A1. When to use LLM agents vs deterministic workflows/state machines vs business rules vs direct API calls

### Takeaway
Every major source converges on the same split: let the LLM *understand* the caller and phrase replies, but put business logic (booking steps, confirmations, eligibility, emergency triage, access control) in code or declarative flows. Start with the simplest design (one prompt plus a few tools). Add structure only where tests show failures, and treat high-risk or irreversible actions as gated steps.

### Cited Findings
- **[Documented]** Anthropic separates "workflows" (LLMs and tools orchestrated through predefined code paths) from "agents" (LLMs that direct their own process and tool use). It advises "the simplest solution possible", often a single optimised LLM call. Workflows suit well-defined tasks that need predictability and consistency. Agents suit open-ended problems where the number of steps can't be predicted. — [Anthropic, Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)
- **[Documented]** The same post lists the workflow patterns: prompt chaining with programmatic "gates" between steps, routing (classify, then send to a specialised handler or a smaller model), parallelisation/voting, orchestrator-workers, and evaluator-optimizer. It says to design tools carefully as an "agent-computer interface" and to "poka-yoke" arguments so mistakes are hard to make. Agents should get ground truth from tool results at every step, and should have stopping conditions and human checkpoints. — [Anthropic, Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)
- **[Documented, via secondary summaries]** OpenAI's "A practical guide to building agents" has a Guardrails section. Secondary summaries say it rates each tool low/medium/high risk by read vs write access, reversibility, permissions and financial impact. High-risk calls trigger a pause or a human. Escalation triggers are (a) exceeding failure thresholds, such as repeated misunderstanding, and (b) high-risk actions like cancellations, refunds and payments until reliability is proven. — [OpenAI guide PDF](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf); [summary](https://publish.obsidian.md/aixplore/AI+Development+%26+Agents/building-effective-ai-agents-openai-guide). I could not read the full text of the official section.
- **[Documented]** OpenAI's Agent Builder safety guide recommends tool approvals and confirmations so users can review operations before they execute. — [OpenAI, Safety in building agents](https://developers.openai.com/api/docs/guides/agent-builder-safety)
- **[Documented]** Rasa CALM: an LLM "command generator" reads the conversation history, relevant flows and slots, and outputs commands. Business logic runs as YAML flows. Flows can mix prescriptive steps (critical rules) with autonomous LLM steps. Branching (for example, different behaviour for minors) should use structured conditions in the flow, not LLM judgement. Access control goes in deterministic flow "guards". — [Rasa CALM concepts](https://rasa.com/docs/learn/concepts/calm/); [Writing flows](https://rasa.com/docs/pro/build/writing-flows.md); [Command generator](https://rasa.com/docs/pro/customize/command-generator)
- **[Vendor claim]** Rasa says CALM stops prompt injection from overriding business logic and gives "zero hallucination in business logic". This is not independently verified. — [Rasa CALM page](https://rasa.com/calm)
- **[Independent/academic]** A paper on task-oriented dialogue proposes combining LLM in-context understanding with deterministic execution of business logic. This is the research basis for CALM. — [arXiv 2402.12234](https://ar5iv.labs.arxiv.org/html/2402.12234)
- **[Documented]** Retell recommends starting with a *single-prompt* agent, which suits simple conversations, prototypes, and 1–3 functions. Move to a *Conversation Flow* (nodes plus transition conditions) only when you need more control or the prompt and tools no longer fit. Retell's rough thresholds are over about 1,000 words or more than 5 functions, and are not hard limits. Retell says flows are "not automatically more reliable", and unnecessary nodes can make simple conversations worse. — [Retell, Choose agent type](https://docs.retellai.com/build/choose-agent-type); [Conversation flow best practices](https://docs.retellai.com/build/conversation-flow/best-practices.md)
- **[Documented]** Retell is retiring multi-prompt agents. Creation stops on 2026-12-15, edits stop on 2027-02-01, and they migrate to Conversation Flow. Single-prompt agents are unaffected. — [Retell deprecation notice](https://docs.retellai.com/deprecation-notice/2026/12-15_multi_prompt_agents)
- **[Vendor claim]** Replicant separates LLM-based and deterministic execution and argues that compliance should be enforced by code, not prompt engineering. — [Replicant, AI agent guardrails](https://www.replicant.com/blog/ai-agent-guardrails-the-replicant-approach)
- **[Vendor claim]** Parloa uses layered guardrails: a content-safety filter plus a dedicated guard LLM ("Conversation Defense") that reads the full conversation every turn. Safety is enforced "at the infrastructure layer", independent of the agent prompt. — [Parloa, Conversation Defense](https://www.parloa.com/labs/insights/inside-conversation-defense/); [Parloa LLM guardrails](https://www.parloa.com/blog/parloa-s-llm-guardrails/)

### Inferences
- **[Inference]** For a dental or appointment receptionist, the decision matrix:
  - **Direct API call / plain code, no LLM:** availability lookup, slot hold, booking write, cancellation write, SMS confirmation, and opening-hours "are you open now" checks. These are deterministic, and the LLM should only fill the arguments.
  - **Structured business rules, as data plus code:** which services can be booked online, new-patient vs recall rules, cancellation windows, deposit policy, and emergency keywords plus red-flag symptom lists. Version these per clinic and keep them out of the prompt prose.
  - **Deterministic flow or state machine:** booking slot-filling and the final "read-back and confirm" step, identity verification before reading or changing an existing appointment, emergency triage (for example, red-flag symptoms route to the emergency number or immediate human, *never* LLM discretion), and consent/recording disclosures.
  - **LLM, single prompt plus tools:** open-ended understanding, small talk, FAQ answering grounded in the knowledge base, rephrasing, and deciding which tool or flow to enter.
  - **Agentic multi-step:** rarely needed for a receptionist. Reserve it for staff-side back-office tasks such as drafting callback notes or summarising, not caller-facing commits.
- **[Inference]** A hybrid fits Rasa/Retell guidance and Anthropic's "gates". The LLM routes and extracts slots. Code validates them (date in future, service exists, slot still free). A fixed confirmation template is read back, and only an explicit yes commits.

### Gaps
- I did not find PolyAI engineering posts with technical detail. The indexed PolyAI content was marketing or sponsored ([CX Today, sponsored](https://www.cxtoday.com/conversational-ai/ai-hallucinations-are-a-roadblock-heres-how-polyai-is-helping-enterprises-push-past-them-polyai/)).
- I did not read Google's agent guidance (for example, the ADK or Agentspace whitepapers) in this pass.
- I found no independent head-to-head study of flow-based vs single-prompt voice agents on booking accuracy.

## A2. Knowledge: RAG vs whole-KB-in-context, structured facts, hallucination controls

### Takeaway
For a small business corpus (tens of documents, typically well under 50k tokens), Anthropic's own guidance is to skip RAG and put the whole knowledge base in the prompt with prompt caching. Hybrid search (vector + BM25 + reranking) and semantic caching add complexity that isn't justified at this size. Hours, prices and policies should be structured data injected or fetched by tool, not retrieved prose.

### Cited Findings
- **[Documented]** Anthropic: "If your knowledge base is smaller than 200,000 tokens (about 500 pages)", include the whole knowledge base in the prompt with no RAG. Prompt caching makes this "significantly faster and more cost-effective". — [Anthropic, Contextual Retrieval](https://www.anthropic.com/engineering/contextual-retrieval)
- **[Documented]** For larger corpora, Contextual Retrieval prepends 50–100 tokens of chunk context before embedding and BM25 indexing. Anthropic reports retrieval failures cut 49% with contextual embeddings plus contextual BM25, and further gains with reranking. These are Anthropic internal tests. — [Anthropic, Contextual Retrieval](https://www.anthropic.com/engineering/contextual-retrieval)
- **[Documented]** Anthropic prompt caching originally claimed up to 90% cost and 85% latency reduction on long prompts. — [Anthropic, Prompt caching](https://www.anthropic.com/news/prompt-caching)
- **[Documented]** Current Anthropic caching economics: 5-minute cache write costs 1.25× base input, 1-hour write costs 2×, and reads cost 0.1× on most models (0.05× on Sonnet/Opus 5.5). A 5-minute cache pays off after one read. Automatic caching is a single top-level `cache_control` field. — [Claude pricing docs](https://platform.claude.com/docs/en/about-claude/pricing)
- **[Documented]** Gemini context caching is priced as a per-token cache read plus hourly storage. For example, gemini-2.5-flash-lite reads cost $0.01/M text plus $1.00/M-tokens per hour storage. — [Google AI Studio pricing](https://aistudio.google.com/docs/pricing)
- **[Documented]** OpenAI cached input is about 10% of base on current small models. For example, gpt-5-mini is $0.25 input and $0.025 cached. — [OpenAI API pricing](https://developers.openai.com/api/docs/pricing)
- **[Vendor claim]** Parloa splits hallucination control into *prevention* (grounding, prompt design) and *mitigation* (guardrails limiting what the agent may say). — [Parloa, hallucinations in customer service](https://www.parloa.com/blog/hallucinations-customer-service/)
- **[Vendor claim]** PolyAI reportedly uses RAG to cross-check generative output against a knowledge base (sponsored article). — [CX Today (sponsored)](https://www.cxtoday.com/conversational-ai/ai-hallucinations-are-a-roadblock-heres-how-polyai-is-helping-enterprises-push-past-them-polyai/)

### Inferences
- **[Inference]** A typical clinic KB (services, FAQs, insurance/NHS/private notes, directions, policies) is likely 5k–40k tokens. That is far below Anthropic's 200k threshold, and below Claude Haiku 5.5's 100k long-prompt price threshold. Putting it all in a cached system prompt avoids retrieval misses entirely. This removes the main RAG failure mode, where the answer exists but isn't retrieved.
- **[Inference]** Hybrid search plus RRF is worth it only for multi-tenant scale or large corpora, such as a group with many sites or long clinical leaflets. Semantic response caching is risky for a receptionist: answers depend on clinic, date and time, so stale or wrong-tenant answers are likely. Prefer provider prompt caching, which is exact-prefix and safe.
- **[Inference]** Keep structured facts as data, for example a `clinic_profile` JSON with hours, holiday closures, price list, cancellation fee and emergency instructions. Render it into the prompt from the database at session start, or expose it via `get_hours(date)` and `get_price(service)` tools. Time-relative answers such as "are you open on Saturday?" should be computed in code. This lets staff edit facts in a UI without re-ingesting documents, and makes answers auditable.
- **[Inference]** Grounding controls:
  1. The system prompt says to answer only from the provided KB and facts, and otherwise say "I'll have the team get back to you" and create a callback task.
  2. Require the model to cite a KB entry ID in a hidden structured field. Log it, and flag answers with no citation for review.
  3. Run an offline groundedness eval with an LLM judge comparing answer and KB.
  4. Never let the LLM quote a price or availability not returned by a tool or present in structured data.

### Gaps
- I found no independent benchmark comparing full-context and RAG accuracy specifically on tiny (<50 document) SMB corpora. The recommendation rests on Anthropic guidance plus inference.
- The "lost in the middle" degradation for 20–40k token contexts on current small models was not re-checked in this pass.

## A3. Tool-calling reliability, idempotency, confirm-before-commit, outages

### Takeaway
Even strong models are inconsistent across repeated runs of the same task (τ-bench pass^k). Booking writes must therefore be guarded in code: idempotency keys, a read-back confirmation before commit, verification of the API response before telling the caller "booked", and a defined fallback (callback task) when the practice-management system (PMS) or calendar is down.

### Cited Findings
- **[Independent]** τ-bench (Sierra; ICLR 2025) tests agents with a simulated user, domain policy rules and API tools in retail and airline domains. gpt-4o with function calling scored about 61% pass^1 on retail and about 35% on airline. Reliability fell sharply under pass^k, the probability that *all* k trials succeed: pass^8 was about 25% on retail. — [τ-bench, arXiv 2406.12045](https://arxiv.org/abs/2406.12045); [ICLR 2025 paper](https://proceedings.iclr.cc/paper_files/paper/2025/file/1b126cc38b8638e07bef37e7b2bb72bf-Paper-Conference.pdf)
- **[Secondary]** alphaXiv's leaderboard lists Claude 3.5 Sonnet (Oct 2024) at 69.2% on retail and 46.0% on airline pass^1. Not verified against the official leaderboard, and newer models will be higher. — [alphaXiv τ-bench](https://www.alphaxiv.org/benchmarks/sierra/tau-bench)
- **[Documented]** Anthropic: agents should take ground truth from environment and tool results each step, with checkpoints and iteration limits. Poka-yoke tool arguments to make errors structurally hard. — [Anthropic, Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)
- **[Documented, secondary summary]** OpenAI: pause or require human approval before high-risk or irreversible tool calls until reliability is established. — [OpenAI practical guide](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf)
- **[Documented]** Vapi Evals can check a single decision point, for example asserting a tool is called only *after* identity verification. — [Vapi simulations overview](https://docs.vapi.ai/observability/simulations-overview)

### Inferences
- **[Inference]** Measure your own agent with pass^k, running each scenario 5–10 times, not single runs. τ-bench shows single-run success overstates consistency.
- **[Inference]** Recommended booking protocol:
  1. LLM extracts slots, and code validates them.
  2. `hold_slot` returns a hold ID with a TTL.
  3. A templated read-back ("Tuesday 9 Dec at 10:30 with Dr X for a check-up, is that right?") requires an explicit yes.
  4. `commit_booking(hold_id, idempotency_key = hash(session_id, slot, patient))` runs, so retries after timeouts can't double-book.
  5. Re-read the booking from the PMS and confirm it exists and matches.
  6. Only then say "you're booked", and send SMS or email confirmation from code.
- **[Inference]** Saga/compensation applies when a booking spans steps (PMS write, deposit link, SMS). If a later step fails, either compensate (release the hold or cancel) or mark the booking "pending staff review" and create a staff task. Never leave a silent partial state.
- **[Inference]** For outages, use a circuit breaker on the PMS integration. When it is open, the agent switches to "take details and promise a callback" mode and creates a high-priority callback task. Do not guess availability. Log integration errors as their own metric.
- **[Inference]** Keep the tool count small (Retell's guidance of ≤5 functions per prompt) and make tool schemas narrow: enums for service type, ISO dates, and resolved patient IDs rather than free text.

### Gaps
- I did not retrieve τ²-bench (dual-control) or newer 2026 τ-bench leaderboard numbers for current small models (Haiku 5.5, GPT-5.x mini/Luna, Gemini 3.x Flash). No current pass^k figures for these models are cited.
- I found no published PMS-integration failure rates for dental systems.

## A4. Model choice and cost for latency-sensitive voice turns (official prices, Dec 2026)

### Takeaway
Text LLM token costs for a receptionist turn are now a fraction of a cent per call on small models, even with the whole KB in a cached prompt. Telephony, speech-to-text (STT) and text-to-speech (TTS), or speech-to-speech audio tokens, dominate cost. Pick the model on latency, tool-calling reliability and EU data residency, not token price.

### Cited Findings
- **[Documented] Anthropic** ([pricing](https://platform.claude.com/docs/en/about-claude/pricing)):
  - Claude Haiku 5.5, prompts ≤100k: $0.10 input, $0.01 cache hit, $0.125 5-minute cache write, $0.50 output.
  - Claude Haiku 5.5, prompts >100k: $0.50 input, $2.50 output.
  - Claude Haiku 4.5: $1 input, $5 output.
  - Claude Sonnet 5 and Sonnet 5.5: $2 input, $10 output. Sonnet 5.5 cache hits are $0.10.
  - Claude 4.7+ models use a new tokenizer producing about 30% more tokens for the same text.
- **[Documented] Anthropic data residency:** the first-party `inference_geo` parameter offers `"us"` (1.1× price) or `"global"`. No EU option is listed on the pricing page. Regional endpoints on Amazon Bedrock and Google Cloud (Google-managed) carry a 10% premium over global endpoints. These are the route for EU-pinned inference. — [Claude pricing](https://platform.claude.com/docs/en/about-claude/pricing)
- **[Documented] OpenAI** ([API pricing](https://developers.openai.com/api/docs/pricing)):

  | Model | Input | Cached input | Output |
  |---|---|---|---|
  | gpt-6-luna | $0.10 | $0.01 | $0.50 |
  | gpt-5.6-luna | $0.20 | $0.02 | $1.20 |
  | gpt-5-mini | $0.25 | $0.025 | $2.00 |
  | gpt-5.4-mini | $0.75 | $0.075 | $4.50 |
  | gpt-5-nano | $0.05 | — | $0.40 |
  | gpt-4.1-mini | $0.40 | — | $1.60 |

  - gpt-realtime-mini and gpt-realtime-2.1-mini: audio $10 input, $20 output; text $0.60 input, $2.40 output.
  - Regional processing (data residency) endpoints carry a 10% uplift for models released on or after 2026-03-05.
  - The ChatGPT/business page lists data residency in the US, EU, UK and others for Enterprise. — [OpenAI pricing page](https://openai.com/api/pricing/)
- **[Documented] Google Gemini API, paid tier** ([pricing](https://aistudio.google.com/docs/pricing)):

  | Model | Input | Output | Notes |
  |---|---|---|---|
  | gemini-2.5-flash-lite | $0.10 | $0.40 | audio input $0.30 |
  | gemini-3.1-flash-lite | $0.25 | $1.50 | |
  | gemini-3.5-flash-lite | $0.30 | $2.50 | |
  | gemini-3.6 / 3.8-flash | $0.75 | $3.75 | rises to $1.50 / $7.50 from 2027-01-01 |

  - Live API (gemini-3.8-live and 3.1-flash-live-preview): audio input $3.00/M or $0.005/min; audio output $12.00/M or $0.018/min.
- **[Secondary, conflicting]** Some aggregators list gemini-2.5-flash-lite at $0.075/$0.30 instead of $0.10/$0.40. The official page shows $0.10/$0.40. — [aicostcheck](https://aicostcheck.com/compare/claude-haiku-4-5-vs-gemini-2-5-flash-lite)

### Inferences
- **[Inference] Worked example:** a 3-minute call is about 12 LLM turns. Each turn has a 30k-token cached KB and system prompt, about 300 fresh input tokens and about 80 output tokens.
  - Claude Haiku 5.5: 360k cache reads × $0.01 + 3.6k × $0.10 + ~1k × $0.50 ≈ **$0.004 per call**.
  - gpt-5-mini: about $0.009 + $0.002 ≈ **$0.011 per call**.
  - Both are far below typical per-minute telephony and voice-stack costs.
- **[Inference] Speech-to-speech cost:** Gemini Live at the published per-minute rates is about $0.023/min of audio in plus out, before text. Note that audio tokens are priced at about 30× text for OpenAI realtime-mini.
- **[Inference] Model selection:** use a small fast model (Haiku 5.5, GPT-5.x Luna or mini, Gemini Flash-Lite) for the live turn, and route hard cases to a larger model off the critical path (Anthropic "routing" pattern). Choose by measured time-to-first-token from an EU region and by tool-call pass^k on your scenario suite.
- **[Inference] Local models (Ollama)** remove per-token cost and keep data on premises. However, they add GPU hosting, ops burden and generally weaker tool-calling reliability. They are not recommended for a v1 production voice path, but are reasonable for offline summarisation or PII redaction.

### Gaps
- I could not obtain independent latency (time-to-first-token) measurements from EU regions for these models.
- Ollama and local-model benchmarks on tool calling were not researched in this pass.
- Gemini EU regional (Vertex AI) pricing uplift was not verified.

## B1. Staff handoff patterns and summary formats

### Takeaway
Use warm transfer (with a whisper summary) only when a human is available and the case needs one now. Otherwise default to a callback queue/task inbox with a structured summary and an SMS/email notification. Summaries should lead with an enumerated reason code and the action needed, generated by a separate LLM call at handoff time.

### Cited Findings
- **[Documented/Vendor]** Retell offers cold, warm and "agentic warm" transfer in one Transfer Call function. Warm transfer whispers a summary to the receiving person before bridging the caller. Agentic warm uses a second AI to call the destination and decide whether to connect. If no one answers within the timeout, the transfer is marked failed and can route to voicemail or another team. — [Retell, call transfers](https://www.retellai.com/learn/how-call-transfers-work-between-ai-voice-agents-and-human-teams); [Retell warm transfer blog](https://retellai.com/blog/how-ai-voice-agents-are-perfecting-the-warm-transfer)
- **[Vendor claim]** Deepgram recommends an enumerated reason code plus a short summary the human can absorb during the bridge. Generate it with a secondary LLM call at transfer time, not in the main system prompt. — [Deepgram, warm transfers](https://deepgram.com/blog/ai-voice-agent-human-handoffs-warm-transfer-calls)
- **[Third-party/anecdotal]** Vapi's warm-transfer summary message is reportedly capped at 1,000 characters. A community user reported the summary not playing to the recipient. No platform detects a human going silent after escalation. — [Macha analysis](https://www.getmacha.com/blog/voice-ai-call-transfer-warm-handoff); [Vapi community thread](https://vapi.ai/community/m/1375755719940243586)
- **[Documented, secondary summary]** OpenAI's guide escalates to a human after failure thresholds (repeated misunderstanding) and for high-risk actions. — [OpenAI practical guide](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf)

### Inferences
- **[Inference]** Small clinics often can't answer a warm transfer, because the front desk is busy with in-person patients. Therefore:
  - **Emergencies:** play the emergency instructions (for example, out-of-hours dental emergency line or NHS 111 in the UK), attempt warm transfer if configured, and on failure create an urgent task plus an SMS to the on-call phone.
  - **Everything else:** create a task in an internal shared inbox (callback queue), with status, assignee and SLA timer. Notify by email or SMS digest.
  - Push to Zendesk, Front or HubSpot only if the clinic already uses them, as one integration target, not the core.
- **[Inference]** Suggested summary schema:
  - reason code (enum: `book`, `reschedule`, `cancel`, `emergency`, `billing_question`, `complaint`, `other`)
  - urgency
  - caller name and phone (verified or unverified)
  - existing patient (yes/no/unknown)
  - what the caller wants, in one sentence
  - what the AI already did, including tool results such as "held slot X, not committed"
  - what staff must do next
  - open questions
  - link to transcript and recording
  - consent flags

  Keep it under about 600 characters for SMS and whisper; full detail goes in the inbox.
- **[Inference]** Track handoff outcomes: transfer answered vs failed, and callback completed within SLA. Unresolved tasks are a key quality signal.

### Gaps
- I found no independent study of which summary formats staff actually use, so the schema above is inference.
- Zendesk, Front and HubSpot API and EU-hosting specifics were not researched in this pass.

## B2. Automated scenario/simulation testing, regression suites, LLM-as-judge pitfalls

### Takeaway
Use simulated-caller testing (persona plus goal plus pass/fail criteria) in two modes: cheap text/chat mode for prompt, tool and logic regressions on every change, and voice mode for ASR, interruption, noise and latency. Run each scenario multiple times (pass^k). Prefer deterministic assertions, such as "was `commit_booking` called with these args?", over LLM-judge scores. Where judges are used, calibrate them against human labels and control for known biases.

### Cited Findings
- **[Documented]** Vapi is deprecating Test Suites in favour of **Simulations** and **Evals**:
  - Simulations: an AI tester with a personality and intent talks to the assistant over voice or chat. Results are scored with structured outputs and latency limits (voice only).
  - Evals: test one decision at a fixed point, for example "tool called only after identity verification".
  - Chat mode is faster and cheaper, for prompt, tool and logic changes. Voice mode is for ASR, TTS and interruptions.
  - Vapi notes synthetic callers don't fully reflect real callers. It recommends supplementing with manual calls and production-call review for noise, accents and interruptions.
  - Sources: [Vapi test suites](https://docs.vapi.ai/test/test-suites); [Vapi simulations overview](https://docs.vapi.ai/observability/simulations-overview); [Vapi voice testing](https://docs.vapi.ai/test/voice-testing); [Vapi simulations best practices](https://docs.vapi.ai/test/simulations-best-practices.md)
- **[Vendor claim / secondary]** Testing vendors and pricing:
  - Hamming: no public prices, sales-led ([Cekura comparison](https://www.cekura.ai/blogs/hamming-alternative); [Slashdot](https://slashdot.org/software/comparison/Cekura-vs-Hamming/)).
  - Cekura: credit-based. The free plan has 300 credits (about 60 minutes of voice testing) and 10 concurrent calls. Cekura's own post cites about $0.25/min. Another source says 5 credits/min with additional seats at $30/month, so sources conflict ([Cekura pricing comparison](https://www.cekura.ai/discover/voice-ai-testing-pricing-comparison)).
  - Coval: reportedly starts at about $100/month, with a public rate card ([Coval vs others](https://www.coval.ai/blog/hamming-vs-cekura); [andrew.ooo comparison](https://andrew.ooo/answers/voice-agent-regression-testing-vendors-coval-cekura-bluejay-roark-hamming-2026/)).
  - These are vendor-authored comparisons. Verify directly.
- **[Independent]** An academic paper benchmarks voice-agent testing platforms ("Testing the Testers"). — [arXiv 2511.04133](https://arxiv.org/html/2511.04133v1). Detailed results were not extracted in this pass.
- **[Independent]** τ-bench's methodology (simulated user plus policy plus tools, pass^k) is the academic template for this kind of testing. — [τ-bench](https://arxiv.org/abs/2406.12045)
- **[Independent] LLM-as-judge pitfalls:**
  - MT-Bench/Chatbot Arena documents position bias and verbosity bias (judges favour longer answers). It could not determine self-enhancement bias from its data. — [arXiv 2306.05685](https://arxiv.org/pdf/2306.05685)
  - Position bias varies by task and judge, and is worst when answers are close in quality. — [arXiv 2406.07791](https://arxiv.org/html/2406.07791v1)
  - The CALM framework catalogues 12 judge biases via perturbation. — [arXiv 2410.02736](https://arxiv.org/html/2410.02736v2)
  - A separate study measures self-preference bias. — [arXiv 2410.21819](https://arxiv.org/pdf/2410.21819)
  - A 2026 study compares nine debiasing strategies across five judge models. — [arXiv 2604.23178](https://arxiv.org/html/2604.23178)

### Inferences
- **[Inference]** Build an in-repo regression suite of about 50–150 scenarios: happy-path booking, reschedule, cancel, new patient, ambiguous dates ("next Friday"), out-of-hours, emergency red flags, out-of-KB question, prompt-injection attempts, angry caller, language switch, PMS outage (mocked 500 errors), and double-booking retry.
  - Assertions should be mostly deterministic: tool called or not, arguments, final DB state, emergency path taken, no price spoken that isn't in data.
  - Use the LLM judge only for tone and groundedness, with pointwise rubrics (not pairwise, to avoid position bias). Use a judge from a different model family than the agent, and periodically calibrate it against human labels.
  - Run chat mode in CI on every prompt or config change with k=5. Run voice mode nightly or pre-release, with noise and accent audio.
- **[Inference]** Open-source text harnesses such as promptfoo or DeepEval can drive the chat-mode suite cheaply. Dedicated voice platforms (Cekura, Coval, Hamming, Vapi/Retell built-ins) add telephony-level audio testing. Start with in-house chat-mode tests and add a voice vendor once call volume justifies it.

### Gaps
- I did not fetch promptfoo or DeepEval docs, Retell's simulation-testing docs, or Hamming/Coval product docs in this pass. Their feature claims and EU data-residency options are unverified.
- I found no independent evidence on how well simulated callers predict real-call failure rates.

## B3. Observability: Langfuse, LangSmith, Phoenix, Helicone, Braintrust; what to monitor

### Takeaway
Langfuse is the strongest fit for an EU/UK SMB product. It is MIT open source with free self-hosting, has an EU cloud region (AWS Ireland), uses transparent unit pricing, and is OpenTelemetry-compatible. LangSmith also offers EU residency on all plans, but has no EU contracting entity. Phoenix is a free self-host option under Elastic License 2.0. Braintrust has an EU data plane, but self-hosting is Enterprise-only. Helicone is reportedly in maintenance mode.

### Cited Findings
- **[Documented] Langfuse Cloud pricing:**

  | Plan | Price | Included units | Data access |
  |---|---|---|---|
  | Hobby | free | 50k/month | 30 days |
  | Core | $29/month | 100k | 90 days |
  | Pro | $199/month | 100k | 3 years, plus a retention-management feature |
  | Enterprise | $2,499/month | — | — |

  - Overage is graduated per 100k units: $8 up to 1M, $7 for 1–10M, $6.50 for 10–50M, $6 for 50M+.
  - Every trace, observation, score and facet result counts as one unit.
  - Regions are US, EU or Japan, plus HIPAA on Enterprise.
  - Source: [Langfuse pricing](https://langfuse.com/pricing)
- **[Documented] Langfuse EU and self-hosting:**
  - The EU region runs on AWS eu-west-1 (Ireland) at cloud.langfuse.com and is fully separated from other regions. The only cross-region copy is a daily Postgres backup to eu-central-1.
  - You can't migrate between regions in place.
  - Self-hosting the MIT-licensed code is free with all core features. Enterprise self-host (SSO, RBAC, audit logs) is custom-priced.
  - Sources: [Langfuse EU data residency / GDPR](https://langfuse.com/resources/engineering/langfuse-eu-data-residency-gdpr); [Langfuse self-host pricing](https://langfuse.com/pricing-self-host)
- **[Secondary]** Langfuse was acquired by ClickHouse in January 2026, with a stated "no change" to pricing, licensing and self-hosting. Reported by an aggregator, not verified with the vendor. — [usagepricing.com](https://usagepricing.com/blueprint/langfuse)
- **[Documented] LangSmith:**
  - EU data residency is available on all tiers at no extra cost, at eu.smith.langchain.com. EU and US pricing are the same.
  - There is no cross-region migration, and no EU legal entity for contracting.
  - It is GDPR, SOC 2 Type II and HIPAA compliant.
  - Developer plan: 5k traces/month free, then $0.005/trace. Plus plan includes 10k traces. Some docs conflict on the base rate.
  - Sources: [LangSmith regions FAQ](https://docs.langchain.com/langsmith/regions-faq); [LangSmith pricing](https://www.langchain.com/langsmith-pricing); [EU residency announcement](https://changelog.langchain.com/announcements/eu-data-residency-for-langsmith); [pricing FAQ](https://docs.langchain.com/langsmith/pricing-faq)
- **[Documented/Vendor] Arize Phoenix:** open source and self-hostable under Elastic License 2.0. Arize hosted tiers offer US, EU or CA data regions. — [Arize pricing](https://www.arize.com/pricing/); [PostHog comparison](https://posthog.com/compare/best-braintrust-alternatives)
- **[Vendor/secondary] Braintrust:**
  - Plans are Starter $0 and Pro $249/month, with Enterprise custom. Self-hosted data plane is Enterprise-only.
  - Its OTLP endpoint has US and EU data planes.
  - The free tier is reportedly 1M trace spans plus 10k eval runs per month.
  - Sources: [PostHog comparison](https://posthog.com/blog/best-braintrust-alternatives); [Braintrust self-hosted evals article](https://braintrust.dev/articles/best-self-hosted-ai-evals-tools-2026)
- **[Unverified secondary]** Helicone has reportedly been in maintenance mode since a March 2026 acquisition. I could not confirm this from a primary source. — [PostHog comparison](https://posthog.com/blog/best-braintrust-alternatives)

### Inferences
- **[Inference] Langfuse volume estimate:** about 1,000 calls/month per clinic × ~15–30 observations each ≈ 15k–30k units per clinic. Ten clinics fit Core ($29 plus about $8–16 overage). 100 clinics (about 2–3M units) is roughly $29 + ~$150–200/month on Cloud EU. Self-host is the fallback for strict residency or cost.
- **[Inference]** Instrument with OpenTelemetry/GenAI semantic conventions so the backend can be swapped. Redact or pseudonymise patient PII (names, phone numbers, DOB, health details) before export. Under UK/EU GDPR, health data is special-category, which favours self-hosted or EU-region tracing with short retention.
- **[Inference] Metrics to monitor:**
  - **Outcome metrics** (per clinic, daily):
    - containment rate (resolved without human)
    - booking success rate
    - booking accuracy (post-hoc PMS reconciliation: booked slot equals what the caller confirmed)
    - transfer attempted vs answered
    - callback tasks created vs closed within SLA
    - emergency-path triggers
    - out-of-KB "I don't know" rate
    - abandonment and hang-up rate
  - **Quality metrics:**
    - groundedness judge score on sampled calls
    - tool error rate by tool
    - repeated-misunderstanding count (OpenAI escalation trigger)
    - customer CSAT or thumbs-down
  - **Performance metrics:**
    - end-to-end voice response latency (p50/p95, user-stop-speaking to first audio)
    - LLM time-to-first-token
    - STT and TTS latency
    - PMS API latency and error rate
  - **Cost metrics:** cost per call and per minute, split by telephony, STT, LLM and TTS, plus tokens per call and cache hit rate.

### Gaps
- Phoenix, Braintrust and Helicone official pricing pages were not fetched directly in this pass. Figures above come from comparison articles.
- I found no independent benchmark of observability overhead or latency added to voice turns.
- Industry benchmark values for containment and booking accuracy in dental or SMB voice AI were not found.
