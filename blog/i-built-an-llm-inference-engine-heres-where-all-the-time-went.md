---
title: "I built an LLM inference engine. Here's where all the time went."
description: "An experiment in C++, CUDA, GPU memory, and the difference between getting a language model to run and getting it to run efficiently."
author: Harshad Karle
date: 2026-12-12
updated: 2026-12-12
tags: [AI, LLM Inference, CUDA, C++, GPU Optimization, SPARK]
draft: false
---

*An experiment in C++, CUDA, GPU memory, and the difference between getting a language model to run and getting it to run efficiently.*

There's something interesting about watching a language model generate text.

You give it a prompt, and tokens start appearing. Sometimes almost instantly. Sometimes painfully slowly.

From the outside, it looks straightforward. A model takes an input, performs some computation, and predicts the next token.

But what actually happens between those tokens?

How much time is spent multiplying matrices? How much is spent moving weights around? How much overhead comes from launching GPU kernels? And why can two implementations running the same model on the same GPU have dramatically different performance?

I wanted to understand those questions beyond the abstractions provided by existing inference libraries.

So I started building [SPARK — Specialized Public Accelerated Runtime for Kernels](https://github.com/harshad-k-135/SPARK), an inference runtime written in C++20 and CUDA.

The objective wasn't to replace [llama.cpp](https://github.com/ggml-org/llama.cpp). It was to understand the engineering decisions that make inference fast.

The first working CUDA implementation generated around **50 tokens per second**. Its first token took nearly seven seconds.

After several rounds of optimization, decoding reached **111.18 tokens per second**, and first-token latency dropped to approximately **840 milliseconds**.

That was substantial progress.

But llama.cpp still performed better.

Understanding both results turned out to be the interesting part.

---

## 1. What I was actually building

SPARK targets a specific workload: batch-one inference for the Qwen3.5-0.8B model on an NVIDIA RTX 3050 Laptop GPU with 6 GB of VRAM.

I deliberately kept the scope narrow.

Rather than attempting to build a general-purpose inference framework supporting dozens of model architectures, I wanted to understand one model deeply enough to implement its execution myself.

The runtime reads a Q4_K_M GGUF model directly and implements its own model loading, byte-level BPE tokenization, CPU reference execution, CUDA execution, recurrent state handling, attention, and sampling.

This distinction matters.

Using an existing inference engine through an API would tell me how to run a model. Implementing the runtime meant dealing with the actual representation of its weights, its computational graph, and the state that must be maintained between generated tokens.

Qwen3.5-0.8B also isn't simply a conventional transformer composed entirely of attention layers. Its architecture combines grouped-query attention with recurrent Gated DeltaNet components.

That introduces additional state-management and execution challenges.

SPARK therefore needed to handle both attention's key-value state and the recurrent state used by DeltaNet.

The implementation includes a CPU execution path, a CUDA path, packed quantized projections, and a local dashboard for running generation and comparing benchmarks.

The complete implementation is available in the [SPARK repository](https://github.com/harshad-k-135/SPARK), with an [architecture description](https://github.com/harshad-k-135/SPARK/blob/main/docs/ARCHITECTURE.md).

## 2. Prefill and decode are two very different problems

One of the most important distinctions in LLM inference is between *prefill* and *decode*.

They involve the same model, but their performance characteristics can be very different.

### Prefill: processing the prompt

Suppose the input contains 512 tokens.

Before generating a response, the model must process those input tokens and update the state required for subsequent generation.

Many operations can be performed across multiple prompt positions together, provided causal dependencies are respected.

This creates opportunities for matrix-matrix multiplication, which GPUs are particularly good at.

A simplified projection looks like:

\[
Y = XW
\]

where \(X\) contains multiple token representations and \(W\) is a weight matrix.

Instead of repeatedly loading the same weights for individual tokens, we can reuse those weights across a batch of input positions.

That difference becomes important when the model has hundreds of millions of parameters.

### Decode: generating one token at a time

After prefill, the model generates its response autoregressively.

At each step, it computes the next token using the current representation and accumulated model state.

Conceptually:

\[
x_{t+1} = \operatorname{SelectToken}(f_\theta(x_t, S_t))
\]

Here, \(S_t\) represents the state carried forward from previous positions, including the relevant attention caches and recurrent state.

The model cannot ordinarily generate token \(t+2\) before determining token \(t+1\).

For batch-one generation, this means much of the execution becomes a sequence of relatively small operations.

The GPU may have enormous computational throughput, but that doesn't guarantee high utilization.

If every generated token requires repeatedly reading quantized weights, unpacking them, launching kernels, and synchronizing dependencies, overhead becomes significant.

That was one of the central problems I encountered.

## 3. The first benchmark

My initial CUDA implementation was functional, but its performance exposed two separate problems.

The first token took too long, and subsequent tokens were generated too slowly.

I compared SPARK with llama.cpp using the same Qwen3.5-0.8B Q4_K_M model artifact and the same RTX 3050 Laptop GPU.

The main benchmark used 512 prompt tokens, 128 generated tokens, greedy decoding, five warm-up runs, and ten measured trials per runtime. The values below are medians.

| Runtime | First token | Prefill | Decode | Peak GPU memory |
|---|---:|---:|---:|---:|
| Initial SPARK CUDA | 6,969 ms | 73.48 tok/s | 50.29 tok/s | 683 MiB |
| Optimized SPARK CUDA | 839 ms | 611.92 tok/s | 111.18 tok/s | 753 MiB |
| llama.cpp CUDA | 144 ms | 3,618.39 tok/s | 121.65 tok/s | 761 MiB |

The initial result was revealing.

SPARK needed almost seven seconds to produce the first token, while llama.cpp needed approximately 144 milliseconds.

Its decoding throughput was also less than half that of llama.cpp.

At first, it might be tempting to describe this as a problem of insufficient GPU compute.

But the GPU was the same.

The model was the same.

The weights were the same.

The difference was how the computation was organized.

And that gave me a much more useful question:

**Where was SPARK spending time that llama.cpp wasn't?**

---

## 4. The first major mistake: treating prompt tokens like generated tokens

The original prefill path repeatedly performed single-token projections.

That meant the runtime was processing prompt positions through operations better suited to decoding.

Consider a weight matrix \(W\) used to transform token representations.

If we process each token independently, we repeatedly compute:

\[
y_i = x_iW
\]

For a prompt containing many tokens, this can result in repeatedly accessing the same weights.

But if we organize multiple token representations into a matrix \(X\), we can instead compute:

\[
Y = XW
\]

This allows the GPU to reuse the weight matrix across multiple input positions and execute a larger matrix multiplication.

The difference isn't mathematical. Both approaches are intended to produce the same projections.

The difference is computational.

The batched version gives the GPU substantially more work per operation and reduces repeated weight handling.

### The first optimization: batched prefill

I introduced a prefill path that processed prompt projections in chunks of up to 128 tokens using FP32 cuBLAS GEMM.

For packed weights, the runtime expanded the required matrices into reusable GPU scratch storage.

The causal attention and recurrent state updates still needed to preserve token ordering.

The result was immediate.

| Metric | Original | Batched prefill |
|---|---:|---:|
| First-token latency | 6,969 ms | 786 ms |
| Prefill throughput | 73.48 tok/s | 653.09 tok/s |
| Decode throughput | 50.29 tok/s | 50.35 tok/s |

First-token latency dropped by approximately **88.7%**.

Prefill throughput increased by nearly **8.9×**.

But decoding barely changed.

That was an important result because it showed that the two performance problems were largely independent.

Batching solved a major inefficiency in prompt processing.

It did almost nothing for generating subsequent tokens.

If I wanted faster decoding, I needed to investigate the single-token execution path separately.

The measurements and implementation details are recorded in the [optimization log](https://github.com/harshad-k-135/SPARK/blob/main/benchmarks/optimization_log.md).

## 5. Hundreds of kernel launches for one token

A GPU kernel launch has overhead.

For a large operation, that overhead may be insignificant compared with the computation performed.

For many small operations, however, launch overhead can become a meaningful part of total execution time.

SPARK's decoder submitted hundreds of kernels for each generated token.

That meant the runtime wasn't simply spending time doing useful mathematical work. It was also paying the cost of repeatedly submitting work to the GPU.

One approach to reducing this overhead is CUDA Graphs.

Instead of independently submitting the same sequence of GPU operations for every decoding step, a CUDA Graph can capture a sequence of operations and replay it.

SPARK introduced bucketed CUDA Graph replay for its packed decoding path.

I expected this to help.

It did — but not nearly as much as the prefill optimization.

Decode throughput increased from 50.35 to 51.83 tokens per second.

That's an improvement of approximately 2.9%.

Useful, but hardly transformative.

This was another lesson: **reducing overhead is valuable only to the extent that overhead is actually limiting performance.**

CUDA Graphs reduced some submission costs, but the kernels themselves still had substantial work to perform.

The next optimization needed to address what those kernels were doing.

---

## 6. Quantized weights: smaller storage doesn't automatically mean faster execution

The model uses quantized weights stored in GGUF formats such as Q4_K and Q6_K.

Quantization reduces the number of bits required to represent model parameters.

That can reduce memory consumption and the amount of data transferred from GPU memory.

But quantized inference introduces another problem.

Before using a weight in arithmetic, the runtime must interpret its packed representation.

A simplified quantized value can be thought of as:

\[
w \approx s(q-z)
\]

where \(q\) is a stored quantized value, \(s\) is a scale, and \(z\) represents an offset where applicable.

Actual GGUF block formats have more specific layouts and scaling rules, but the general principle remains: stored integers and packed bits must be converted into values suitable for computation.

For single-token decoding, SPARK performs matrix-vector multiplication:

\[
y = Wx
\]

This is commonly called GEMV.

The problem was that the packed-weight kernels were doing unnecessary repeated work while extracting values from quantized blocks.

The optimization opportunity wasn't simply to perform fewer mathematical operations.

It was to make better use of the bytes already being loaded.

### Reusing Q6_K block data

One of the first significant decode improvements targeted Q6_K projections.

The original implementation repeatedly extracted information from packed weight blocks.

I implemented a specialized warp-level kernel that reused Q6_K low-bit and high-bit stripes and the associated block multiplier across consecutive products.

The goal was to reduce repeated unpacking work while preserving the existing FP32 arithmetic and reduction behavior.

The result:

| Metric | Before | After |
|---|---:|---:|
| Decode throughput | 51.83 tok/s | 69.56 tok/s |
| P95 decode latency | 2,467 ms | 1,835 ms |

Decode throughput improved by approximately **34.2%**.

This was much more significant than the CUDA Graph improvement.

The kernel was doing less redundant work per projection.

### Reusing Q4_K packed bytes

The next major improvement targeted Q4_K projections.

Profiling had shown substantial time spent in the MLP stages, and the relevant matrices included Q4_K weights.

In a four-bit representation, a byte can hold two quantized values.

Rather than repeatedly extracting information from the same packed byte, the specialized kernel reused the byte and its block-level information across consecutive products.

With the Q6_K optimization already enabled, adding the Q4_K specialization increased decoding throughput from 68.57 to 111.06 tokens per second in a paired comparison.

That's an improvement of approximately **62%** for that experiment.

An independent final session reproduced approximately 111.10 tokens per second.

This was the optimization that brought SPARK much closer to llama.cpp's decoding throughput.

It also changed how I thought about GPU performance.

The answer wasn't always a more sophisticated algorithm or a larger kernel.

Sometimes the improvement came from understanding a data format well enough to stop decoding the same information unnecessarily.

---

## 7. Why the fastest-looking optimization wasn't always the best one

One of the more interesting experiments involved FP16 operands for batched prefill.

The hypothesis was reasonable.

If matrix multiplication was expensive, reducing operand precision could potentially improve throughput.

Profiling had measured approximately 137.85 milliseconds in a dominant SGEMM kernel and 67.95 milliseconds in packed-weight expansion during the investigated prefill path.

Using FP16 matrix and activation operands with FP32 accumulation appeared promising.

I implemented an experimental path that changed the precision of the prefill GEMM operands while leaving the packed decode path unchanged.

The result was disappointing.

First-token latency increased from 794.56 to 815.15 milliseconds.

Prefill throughput fell from 646.16 to 629.70 tokens per second.

The candidate also increased the process working set.

The experiment passed the correctness checks, but it didn't improve performance.

So I reverted it from the default path.

Why?

The measurements alone don't prove a single root cause. Additional conversion work and library state were plausible contributors, but the available results didn't establish precisely how much each contributed.

What they did establish was that the proposed optimization was not beneficial under the tested conditions.

That distinction matters.

A theoretically faster arithmetic format doesn't guarantee a faster end-to-end system.

Performance depends on the complete execution path, including conversions, memory layout, kernel selection, launch behavior, and the work surrounding the operation.

An optimization is only an optimization if the measured workload benefits from it.

---

## 8. The performance after optimization

After introducing batched prefill, bucketed CUDA Graph replay, and specialized packed Q6_K and Q4_K projection kernels, I repeated the comparison.

The optimized runtime reached:

- **111.18 tokens/sec** decoding throughput.
- **839 ms** first-token latency.
- **611.92 tokens/sec** prefill throughput.
- **753 MiB** sampled peak GPU board memory.

Compared with the original implementation, decoding throughput improved by approximately 2.21×.

First-token latency decreased by approximately 88%.

These are substantial improvements for the same target model and GPU.

But the more interesting comparison was still against llama.cpp.

| Metric | Optimized SPARK | llama.cpp |
|---|---:|---:|
| First-token latency | 839 ms | 144 ms |
| Prefill throughput | 611.92 tok/s | 3,618.39 tok/s |
| Decode throughput | 111.18 tok/s | 121.65 tok/s |

SPARK was now much closer in decoding throughput.

It achieved approximately 91.4% of llama.cpp's measured decoding rate on this workload.

But first-token latency remained almost six times higher.

This tells a more nuanced story than simply saying SPARK became fast.

The decoding path had improved considerably.

The prefill path still had substantial room for improvement.

And optimizing one did not automatically optimize the other.

## 9. Why llama.cpp was still faster

It's tempting to attribute the remaining gap to a single missing optimization.

But inference performance rarely works that way.

A mature runtime such as llama.cpp benefits from extensive optimization across model execution, memory layouts, kernel implementations, scheduling, and hardware-specific execution paths.

SPARK was a much narrower implementation designed to investigate those mechanisms.

The measurements revealed two distinct gaps.

### The decoding gap

At 512 input tokens, SPARK generated 111.18 tokens per second, while llama.cpp generated 121.65.

That left a throughput difference of approximately 9.4% relative to SPARK.

At 128 input tokens, the gap was smaller: SPARK reached 117.77 tokens per second against llama.cpp's 124.65.

This variation suggests that workload shape matters, even when comparing the same model and GPU.

Possible sources of the remaining decode gap include differences in kernel efficiency, memory access patterns, launch overhead, and execution scheduling.

But those are hypotheses, not independently established explanations for the entire difference.

Identifying the precise contribution of each would require further controlled profiling.

### The prefill gap

The prefill difference was much larger.

SPARK processed approximately 612 prompt tokens per second, compared with llama.cpp's 3,618.

This indicated that there was still significant inefficiency in prompt processing.

The batched projection optimization had eliminated one major problem, but it hadn't transformed every operation into an efficient batched computation.

Attention preparation, causal attention, recurrent state updates, matrix multiplication, and weight expansion still offered opportunities for improvement.

The remaining problem wasn't simply to make the GPU perform more arithmetic.

It was to organize the work so that the GPU spent less time on repeated operations and unnecessary overhead.

### Continuing beyond the initial benchmark

The 111.18 tokens/sec result represents an important optimization milestone, not the final limit of the project.

Subsequent experiments in SPARK's development history investigated additional prefill optimizations, including batched attention preparation, parallel causal attention, larger prompt chunks, persistent prefill weights, chunked recurrent execution, and warp-level reductions.

Some improved first-token latency in their tested configurations. Others introduced memory trade-offs or failed to improve the target workload.

For example, a later experiment processing recurrent prefill operations in chunks reduced median first-token latency from 540.77 to 308.12 milliseconds in a paired comparison. That configuration used additional optimizations and a substantially larger GPU memory footprint than the earlier baseline.

Another experiment with warp-reduced attention scores reduced first-token latency from 307.36 to 264.40 milliseconds.

Those are separate experimental configurations, not directly interchangeable with the original 753 MiB benchmark.

This is why I think performance work is best understood as a sequence of controlled experiments rather than a single final number.

Each optimization changes the system's behavior, and sometimes its memory requirements, correctness risks, or performance on other workloads.

The full progression, including rejected experiments, is documented in the [SPARK optimization history](https://github.com/harshad-k-135/SPARK/blob/main/benchmarks/optimization_log.md).

---

## 10. Speed is useless if the output is wrong

There was another constraint throughout the optimization process: correctness.

A faster inference runtime isn't useful if its optimizations silently change the model's behavior.

This is especially important when working with quantized weights, custom GPU kernels, recurrent state, and alternative arithmetic paths.

Two implementations can produce plausible-looking text while computing different results.

That makes visual inspection of generated responses a poor correctness test.

I used several levels of validation.

### Unit-level correctness

The runtime includes tests for packed-weight decoding, CUDA operations, sampling, and recurrent components.

These help isolate problems that might otherwise appear only during full generation.

For example, a packed GEMV kernel can be compared against a reference implementation using decoded weights.

If the projection produces incorrect values, there's little point in measuring how quickly it runs.

### Golden token comparisons

SPARK's correctness checks also compared generated token IDs against a reference runtime.

One validation suite used 20 prompts and 64 continuation tokens per prompt, producing 1,280 token positions to compare.

The benchmark comparisons additionally checked generated sequences against llama.cpp.

Across the reported final comparison and independent repeat, SPARK matched every generated token, covering **5,120 generated token IDs**.

This is stronger evidence than saying the responses looked similar.

However, identical greedy output tokens do not imply identical intermediate floating-point values.

Small numerical differences can exist without changing the highest-scoring token.

That's why the project also records numerical comparison information and operation-level tests.

Correctness is not something to check only after optimization.

It is a constraint that every optimization must satisfy.

---

## 11. One failed experiment taught me more than a successful benchmark

An experiment involving persistent GPU prefill weights is a useful example.

The idea was to avoid repeatedly expanding packed weights by keeping an expanded FP32 representation in GPU memory.

This could reduce work during prefill, at the cost of additional VRAM.

The initial implementation failed its first golden correctness test.

The generated sequence diverged, and a diagnostic comparison found that a cached GPU weight value did not match its CPU-decoded reference.

At that point, there was no valid performance result to celebrate.

The candidate was rejected pending investigation.

A subsequent experiment identified an ordering problem: the GPU expansion could begin before a host-to-device upload had completed on the relevant execution path.

The corrected implementation synchronized the upload before expansion.

After that change, the cached matrices passed the diagnostic checks, and the golden generation tests passed.

The corrected configuration reduced first-token latency from 534.52 to 487.35 milliseconds in its paired comparison.

But it also increased sampled peak GPU board memory from approximately 820 MiB to 2,716 MiB.

That is a very different trade-off from the original low-memory packed execution path.

The optimization was retained as an optional mode rather than treated as an unconditional improvement.

This experiment reinforced something important:

**An optimization has at least three questions to answer: Is it correct? Is it faster? And what does it cost?**

Ignoring any one of those can lead to misleading conclusions.

---

## 12. What building SPARK changed about how I understand inference

Before working on SPARK, I understood the broad computational structure of transformer inference.

I knew about attention, matrix multiplication, quantization, and GPU acceleration.

But implementing these operations exposed details that are easy to overlook when using an existing framework.

A few lessons stood out.

### A GPU doesn't automatically make code fast

Running an operation on the GPU says very little about how efficiently it uses the GPU.

Small kernels, repeated memory accesses, unnecessary unpacking, and excessive launches can consume time even when the hardware is capable of much more.

The execution strategy matters as much as the execution device.

### Prefill and decoding need different optimization strategies

Prefill benefits from processing multiple tokens together.

Decoding often involves matrix-vector operations and sequential state updates.

Treating both phases identically leaves substantial performance on the table.

The first major SPARK optimization improved prefill dramatically while leaving decode almost unchanged.

That result made the distinction impossible to ignore.

### Data representation is part of the algorithm

Quantization isn't just a way to make model files smaller.

The representation determines how weights are loaded, decoded, and used during computation.

Understanding Q4_K and Q6_K storage layouts made it possible to remove redundant work from packed projection kernels.

That produced some of the largest decoding improvements in the project.

### Profiling beats intuition

CUDA Graphs helped, but only modestly.

FP16 prefill operands looked promising, but the tested implementation performed worse.

Packed-weight reuse produced much larger decoding improvements.

Without measurements, it would have been easy to prioritize the wrong work.

### Performance numbers need context

A throughput number without the model, GPU, prompt length, output length, precision, runtime configuration, and benchmark methodology is difficult to interpret.

Even on the same hardware, different prompt lengths or memory strategies can change the result.

That's why the benchmark protocol matters as much as the headline number.

### Mature software is an engineering achievement

Building SPARK gave me a greater appreciation for the work behind established inference runtimes.

A fast implementation isn't just a collection of individually fast kernels.

It's the result of many decisions about memory, scheduling, numerical behavior, model architecture, and workload-specific execution.

The remaining gap between SPARK and llama.cpp was not discouraging.

It provided a concrete set of engineering problems worth investigating.

---

## 13. Reproducing the experiment

The source code, benchmark harness, implementation notes, and results are available in the public repository.

**Source:** [SPARK on GitHub](https://github.com/harshad-k-135/SPARK)

The verified Windows environment used an NVIDIA RTX 3050 Laptop GPU with 6 GB VRAM, CUDA Toolkit 12.8, MinGW GCC, and the Qwen3.5-0.8B Q4_K_M GGUF model.

The repository provides a PowerShell setup script, CPU and CUDA build paths, correctness tests, and a benchmark harness for comparing SPARK against llama.cpp.

The main benchmark configuration uses:

| Parameter | Value |
|---|---|
| Model | Qwen3.5-0.8B Q4_K_M GGUF |
| GPU | RTX 3050 Laptop GPU |
| Prompt length | 512 tokens |
| Generated output | 128 tokens |
| Sampling | Greedy |
| Warm-up runs | 5 |
| Measured trials | 10 |
| Reported statistic | Median |
| Comparison runtime | llama.cpp b10159 CUDA |

The repository includes the commands required to build the runtime and run the comparison. The benchmark harness supports enabling batched prefill, bucketed CUDA Graph replay, and the specialized Q4_K and Q6_K GEMV kernels.

For the complete reproduction procedure, see the [benchmark protocol](https://github.com/harshad-k-135/SPARK/blob/main/docs/BENCHMARK_PROTOCOL.md) and [results documentation](https://github.com/harshad-k-135/SPARK/blob/main/docs/RESULTS.md).

### Limitations

SPARK is not a general-purpose replacement for established inference frameworks.

It targets a particular model architecture and hardware environment. Its performance results should not be generalized to larger models, different GPUs, larger batches, or other quantization formats without additional testing.

The main comparison focuses on a specific batch-one workload. The GPU memory values are sampled board measurements under the documented benchmark conditions, not a universal statement about the minimum memory needed for inference.

Some experimental optimizations trade memory for latency. Others remain optional because their benefits have not been established across all supported workload shapes.

The project also does not establish that every individual kernel is optimal.

There is still room for improved prefill execution, reduced memory traffic, better kernel scheduling, and further investigation of the remaining performance gap.

These limitations are part of the engineering story, not something to hide.

---

## 14. The point wasn't to beat llama.cpp

SPARK started with a question about what actually happens when a language model generates a token.

It became an investigation into how much of inference performance depends on decisions that are almost invisible at the application layer.

The initial runtime generated approximately 50 tokens per second.

After optimizing prompt processing, GPU execution overhead, and packed-weight projections, it reached 111.18 tokens per second in the main measured configuration.

First-token latency fell from nearly seven seconds to approximately 840 milliseconds.

Later experiments continued investigating the prefill bottleneck and the trade-offs involved in reducing it further.

But the most valuable result wasn't a particular throughput number.

It was learning to connect a performance symptom to an actual implementation detail.

A slow first token could point toward inefficient prompt processing.

A slow decoding loop could involve repeated weight unpacking.

A seemingly beneficial precision change could introduce enough overhead to make the complete system slower.

And a faster implementation could still be unacceptable if it failed correctness tests.

That's the part of inference engineering I find most interesting.

The difference between code that runs and code that runs efficiently is often hidden in the details: memory layout, launch behavior, data reuse, state management, and the decisions made around the arithmetic itself.

SPARK is still an experiment in understanding those details.

And that's exactly why I built it.

---

## References and further reading

**Project and experimental evidence**

- [SPARK — Source code and setup](https://github.com/harshad-k-135/SPARK)
- [SPARK architecture and tensor layout](https://github.com/harshad-k-135/SPARK/blob/main/docs/ARCHITECTURE.md)
- [Benchmark results and correctness checks](https://github.com/harshad-k-135/SPARK/blob/main/docs/RESULTS.md)
- [Optimization history, including rejected experiments](https://github.com/harshad-k-135/SPARK/blob/main/benchmarks/optimization_log.md)
- [Benchmark methodology](https://github.com/harshad-k-135/SPARK/blob/main/docs/BENCHMARK_PROTOCOL.md)
- [Known limitations](https://github.com/harshad-k-135/SPARK/blob/main/docs/LIMITATIONS.md)

**Technical references**

- [llama.cpp — LLM inference in C/C++](https://github.com/ggml-org/llama.cpp)
- [NVIDIA CUDA C++ Programming Guide](https://docs.nvidia.com/cuda/cuda-c-programming-guide/)
- [NVIDIA CUDA Graphs](https://developer.nvidia.com/blog/cuda-graphs/)
- [NVIDIA cuBLAS documentation](https://docs.nvidia.com/cuda/cublas/)
- [GGUF file format specification](https://github.com/ggml-org/ggml/blob/master/docs/gguf.md)
- [Qwen3.5 model family](https://huggingface.co/collections/Qwen/qwen35)

*All SPARK performance figures discussed here refer to documented experimental configurations. The main 111.18 tokens/sec result is a specific optimization milestone, not a claim about every subsequent version or hardware configuration.*
