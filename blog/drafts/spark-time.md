---
title: "I built an LLM inference engine. Here's where all the time went."
description: "A measurement-led investigation of SPARK's prefill and decode paths."
author: Harshad Karle
date: 2026-12-12
updated: 2026-12-12
tags: [inference, CUDA, SPARK]
draft: true
---

The first token and the next token do different work. SPARK provides one narrow way to examine that distinction: batch-one Qwen3.5-0.8B Q4_K_M on an RTX 3050 Laptop GPU.

The repository reports a median first-token latency of 6,969 ms for serial CUDA and 839 ms for tuned CUDA, using 512 prompt tokens, 128 greedy outputs, five warm-ups and ten measured trials. Decode rose from 50.29 to 111.18 tokens per second. The comparison llama.cpp b10159 run achieved 144 ms and 121.65 tokens per second. These are measured results, not a decomposition of where every millisecond went.

SPARK's packed path, shared prefill projections and CUDA Graph replay are described in its [README](https://github.com/harshad-k-135/SPARK). Before attributing improvements to individual changes, collect paired profiler traces and ablations. The model file's source revision is unverified; the repository documents its hash and test protocol.

## Investigation still needed

Measure stage timings, memory traffic and launch overhead across input lengths. Separate cold start from warm execution, preserve raw trials, and compare matched conditions. Do not infer causal attribution from the aggregate medians alone.
