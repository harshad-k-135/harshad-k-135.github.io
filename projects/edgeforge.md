# EdgeForge

EdgeForge investigates hardware-aware model optimization. The [Ayush-Kulkarni branch](https://github.com/harshad-k-135/EdgeForge/tree/Ayush-Kulkarni) contains scripts and evaluation artifacts for base, pruned, distilled and quantized models.

## Problem and approach

An optimized model must balance size, latency and prediction quality on its target device. The existing portfolio describes pruning, distillation, TensorFlow Lite export and Raspberry Pi benchmarking. The repository includes reports for Raspberry Pi and other environments.

<div class="diagram"><span>Base model</span> → <span>Prune / distill</span> → <span>Quantize</span> → <span>Export</span> → <span>Evaluate on device</span></div>

## Evidence and limitations

One [Raspberry Pi report](https://github.com/harshad-k-135/EdgeForge/blob/Ayush-Kulkarni/results/evaluation_report_raspi.md) explicitly labels latencies as user-reported and says their timing scope was unspecified. It also states that accuracy was not independently recomputed from Raspberry Pi outputs. Those limitations prevent treating the report as a complete controlled device benchmark. See the branch for its data, configuration and reproduction steps.

Future experiments should capture raw per-image timings, preprocessing, thermal conditions and accuracy from the same target device.
