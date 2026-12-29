# Recorded Evaluation Metrics

This document summarizes the recorded evaluation artifacts checked into the repository for Modules 2, 3, and 4.

## Module 2: Custom Transformers

Source: `services/module2_transformers/checkpoints/metrics_report.json`

- **Device:** `cpu`
- **Vocabulary size:** `493`
- **Encoder-only classifier:**
  - Final train loss: `0.0003`
  - Final val loss: `0.0004`
  - Test accuracy: `1.0`
- **Decoder-only language model:**
  - Final train loss: `0.1366`
  - Final val loss: `0.1519`
  - Perplexity proxy: `1.16`
- **Encoder-decoder summarizer:**
  - Final train loss: `0.0143`
  - Final val loss: `0.0083`
  - Test token-overlap F1: `1.0`

## Module 3: Grounded Banking RAG

Source: `services/module3_rag/eval_report.json`

- **Total questions:** `20`
- **Top-k:** `5`
- **Hits:** `20`
- **Retrieval hit rate:** `1.0`

Re-run evaluation locally with:

```powershell
python services\module3_rag\evaluate_rag.py
```

## Module 4: Offline Camp Tutor Comparison

Source: `services/module4_offline/eval_comparison.json`

- **Total evaluation cases:** `20`
- **Base model:** `qwen2.5:1.5b` (average F1: `0.2393`)
- **Tuned model:** `moneysmart-tutor:1.5b` (average F1: `0.4987`)

Notable sample improvements include Indian-specific banking facts such as DICGC coverage (up to Rs 5 lakh per depositor per bank), cheque validity (3 months), passbook `CR` meaning, cyber fraud helpline `1930`, and UPI refund safety.
