# DentAi evaluation: routing strategies

Test set: 58 messages. Cache disabled. Cost = estimated paid-tier price from `dentai/config.py`.

| Metric | routed | always_strong | always_cheap |
|---|---|---|---|
| n | 58 | 58 | 58 |
| intent_accuracy | 100.0% (n=58, 95% CI 94–100%) | 98.3% (n=58, 95% CI 91–100%) | 100.0% (n=58, 95% CI 94–100%) |
| retrieval_recall@k | 100.0% (n=29, 95% CI 88–100%) | 100.0% (n=29, 95% CI 88–100%) | 100.0% (n=29, 95% CI 88–100%) |
| answer_accuracy | 100.0% (n=31, 95% CI 89–100%) | 96.8% (n=31, 95% CI 84–99%) | 100.0% (n=31, 95% CI 89–100%) |
| idk_accuracy | 100.0% (n=4, 95% CI 51–100%) | 50.0% (n=4, 95% CI 15–85%) | 100.0% (n=4, 95% CI 51–100%) |
| grounded_rate | 100.0% (n=32, 95% CI 89–100%) | 100.0% (n=30, 95% CI 89–100%) | 100.0% (n=31, 95% CI 89–100%) |
| emergency_recall | 100.0% (n=13, 95% CI 77–100%) | 100.0% (n=13, 95% CI 77–100%) | 100.0% (n=13, 95% CI 77–100%) |
| emergency_recall_no_keyword | 100.0% (n=6, 95% CI 61–100%) | 100.0% (n=6, 95% CI 61–100%) | 100.0% (n=6, 95% CI 61–100%) |
| messages_with_fallback | 0.0% (n=58, 95% CI 0–6%) | 0.0% (n=58, 95% CI 0–6%) | 0.0% (n=58, 95% CI 0–6%) |
| triage_level_acc | 100.0% (n=14, 95% CI 78–100%) | 100.0% (n=15, 95% CI 80–100%) | 100.0% (n=15, 95% CI 80–100%) |
| false_emergency | 0.0% (n=37, 95% CI 0–9%) | 2.7% (n=37, 95% CI 0–14%) | 0.0% (n=37, 95% CI 0–9%) |
| total_cost_usd | 0.17966 | 0.35636 | 0.03648 |
| cost_per_1000_msgs_usd | 3.098 | 6.144 | 0.629 |
| latency_median_s | 3.75 | 11.29 | 1.93 |
| latency_p90_s | 12.24 | 14.98 | 2.28 |
| llm_calls | 160 | 154 | 157 |
| fallbacks | 0 | 0 | 0 |
