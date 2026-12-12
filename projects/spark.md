# SPARK: building an inference runtime

SPARK is a native C++20 and CUDA runtime targeting batch-one Qwen3.5-0.8B generation on an RTX 3050 Laptop GPU. It reads a local Q4_K_M GGUF and uses llama.cpp as an external benchmark. [Source and benchmark evidence](https://github.com/harshad-k-135/SPARK).

## Problem and constraints

How much of the path from model file to token can be built and measured on a laptop GPU? The target is deliberately narrow: one model family, batch one, a 6 GiB GPU and a specific quantized model file. The result should not be generalized to other models or hardware.

## Architecture

<figure><img src="/assets/images/projects/spark-pipeline.svg" alt="Model weights and prompt flow through loading, tokenization, prefill, stateful decoding and token output."><figcaption>SPARK's inference path, simplified from the repository architecture.</figcaption></figure>

The native runtime implements a GGUF loader, byte BPE tokenizer, recurrent Gated DeltaNet, grouped-query attention and packed CUDA projections. Packed weights retain mixed Q4_K, Q5_K, Q6_K, Q8_0 and F32 storage. Prefill shares projections in 128-token chunks; decode supports specialized packed GEMV and bucketed CUDA Graph replay.

## Experiment

The repository reports the same Qwen3.5-0.8B Q4_K_M artifact, 512 prompt tokens, 128 greedy output tokens, five warm-ups and ten measured trials per runtime. The numbers below are medians. The reference is llama.cpp b10159 CUDA.

| Runtime | First token | Prefill | Decode | Peak VRAM |
|:--|--:|--:|--:|--:|
| SPARK serial CUDA | 6,969 ms | 73.48 tok/s | 50.29 tok/s | 683 MiB |
| SPARK tuned CUDA | 839 ms | 611.92 tok/s | 111.18 tok/s | 753 MiB |
| llama.cpp b10159 CUDA | 144 ms | 3,618.39 tok/s | 121.65 tok/s | 761 MiB |

<div class="viz"><strong>Decode throughput</strong><p class="caption">Measured medians, tokens per second; longer is faster.</p><div class="barrow"><span>SPARK serial</span><span class="bar" style="width:41%"></span><strong>50.29</strong></div><div class="barrow"><span>SPARK tuned</span><span class="bar" style="width:91%"></span><strong>111.18</strong></div><div class="barrow"><span>llama.cpp</span><span class="bar" style="width:100%"></span><strong>121.65</strong></div></div>

The repository reports that all 5,120 emitted token IDs matched llama.cpp across the main final comparison and its independent repeat. This is a correctness check for those workloads, not proof of universal equivalence. llama.cpp remains faster in this comparison.

## Limitations and next questions

The comparison is hardware-, model-, prompt- and implementation-specific. The repository notes that the supplied GGUF source revision is unverified. Longer contexts, other model architectures and concurrent workloads require separate measurements. Future investigations can isolate prefill, memory traffic and launch overhead.

## Reproduce

The [benchmark protocol](https://github.com/harshad-k-135/SPARK/blob/main/docs/BENCHMARKING.md), [results](https://github.com/harshad-k-135/SPARK/blob/main/docs/RESULTS.md) and [comparison harness](https://github.com/harshad-k-135/SPARK/blob/main/benchmark/comparison/compare_cuda.cjs) document dependencies, commands and raw artifacts. Run the comparison on matching hardware and weights before drawing conclusions.
