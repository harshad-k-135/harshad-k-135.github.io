# Article backlog

Investigations only; none of these conclusions are established.

## 1. I built an LLM inference engine. Here's where all the time went.

- Research question: Which stages dominate latency?
- Experiment plan: Profile SPARK prefill and decode across prompt lengths.
- Required measurements: stage time, launches, bandwidth.
- Technical references: SPARK BENCHMARKING.md; NVIDIA Nsight Compute.
- Proposed visualization: stacked timeline.

## 2. What actually happens between two generated tokens?

- Research question: How does one decode step progress?
- Experiment plan: Trace a single greedy step.
- Required measurements: kernel time, state size, token IDs.
- Technical references: SPARK architecture; CUDA programming guide.
- Proposed visualization: step-through pipeline.

## 3. Your GPU is fast. Your memory isn't.

- Research question: When is decoding bandwidth-bound?
- Experiment plan: Compare throughput across tensor sizes.
- Required measurements: bytes moved, achieved bandwidth, latency.
- Technical references: NVIDIA roofline methodology.
- Proposed visualization: roofline.

## 4. Why the first token takes longer than the next hundred.

- Research question: How does prefill scale with prompt length?
- Experiment plan: Sweep input lengths with fixed output.
- Required measurements: TTFT, prefill tokens/s, variance.
- Technical references: SPARK benchmarking protocol.
- Proposed visualization: prefill/decode timeline.

## 5. One matrix multiplication, six implementations.

- Research question: Which implementation choices affect throughput?
- Experiment plan: Benchmark CPU, naive and tiled kernels with matched inputs.
- Required measurements: latency, FLOPs, error.
- Technical references: CUDA programming guide; cuBLAS.
- Proposed visualization: matrix tiling.

## 6. Five agents walked into a research pipeline. Did they make it better?

- Research question: Do multiple agents improve grounded answers?
- Experiment plan: Compare controlled single-agent and multi-agent runs.
- Required measurements: quality, citations, cost, latency.
- Technical references: Groundwork AI repository.
- Proposed visualization: orchestration graph.

## 7. A citation is not evidence.

- Research question: How often do citations support their claims?
- Experiment plan: Manually audit generated claims against source passages.
- Required measurements: support rate, reviewer agreement.
- Technical references: Groundwork AI; source evaluation literature.
- Proposed visualization: claim-to-source inspector.

## 8. How much intelligence fits inside 6 GB of VRAM?

- Research question: What workloads fit and at what cost?
- Experiment plan: Sweep model and context sizes.
- Required measurements: VRAM, throughput, quality.
- Technical references: SPARK results; model cards.
- Proposed visualization: memory budget.

## 9. Can an ESP32 remember a conversation?

- Research question: What state representation fits embedded memory?
- Experiment plan: Test context retention on hardware.
- Required measurements: RAM, latency, retention accuracy.
- Technical references: ESP32 and FreeRTOS documentation.
- Proposed visualization: context graph.

## 10. How much does one AI query cost in energy?

- Research question: How does energy vary by workload?
- Experiment plan: Measure wall power around repeated queries.
- Required measurements: joules, idle baseline, tokens.
- Technical references: device power measurement documentation.
- Proposed visualization: energy per query.

## 11. A smaller model isn't necessarily a faster model.

- Research question: When do smaller models fail to improve latency?
- Experiment plan: Compare matched implementations and hardware.
- Required measurements: latency, memory traffic, quality.
- Technical references: model cards; inference profiling docs.
- Proposed visualization: model comparison.

## 12. The mathematics hiding inside a tabla.

- Research question: How do resonances shape a tabla stroke?
- Experiment plan: Record strokes and inspect spectra.
- Required measurements: sample rate, frequency, amplitude.
- Technical references: Fourier analysis textbooks.
- Proposed visualization: spectrum and waveform.

## 13. How does a machine actually see an image?

- Research question: How do convolution filters transform an image?
- Experiment plan: Apply controlled kernels to test images.
- Required measurements: kernel values, pixel outputs.
- Technical references: OpenCV documentation.
- Proposed visualization: convolution grid.

## 14. The mathematics behind eliminating unnecessary logic gates.

- Research question: How does Boolean minimization reduce circuits?
- Experiment plan: Compare expressions and gate counts.
- Required measurements: truth tables, gate count, equivalence.
- Technical references: K-Map Solver paper; Boolean algebra.
- Proposed visualization: K-map grouping.

## 15. Why I built a laboratory inside a browser.

- Research question: Which visual tools improve understanding?
- Experiment plan: Test prototypes with representative tasks.
- Required measurements: task success, response time, feedback.
- Technical references: LabKit source when available.
- Proposed visualization: interactive component gallery.
