# SPARK comparison record

This folder records how to reproduce the upstream comparison; it does not claim a new run. The source of record is SPARK commit `413cd68fce0a6a904b278b20eda11048d5917bb1` and its [benchmark protocol](https://github.com/harshad-k-135/SPARK/blob/413cd68fce0a6a904b278b20eda11048d5917bb1/docs/BENCHMARKING.md), [results](https://github.com/harshad-k-135/SPARK/blob/413cd68fce0a6a904b278b20eda11048d5917bb1/docs/RESULTS.md) and raw trial files linked there.

Reported setup: RTX 3050 Laptop GPU (6 GiB), Qwen3.5-0.8B Q4_K_M GGUF, batch one, 512 input tokens, 128 greedy outputs, five warm-ups and ten measured trials. `reported-medians.csv` transcribes summary medians, not raw individual trials. Model file source revision is unverified; see upstream for its hash and environment.

After building the specified source and installing dependencies, the repository documents this Windows command (replace each path):

```powershell
node benchmark/comparison/compare_cuda.cjs build/cpu/spark.exe PATH_TO_LLAMA_SERVER PATH_TO_MODEL_GGUF build/spark-vs-llama-cuda.json --batch-prefill --bucket-graph --q4-block-gemv --q6-block-gemv
```

Hardware, model, prompt and software changes require a new experiment and must not be conflated with these medians.
