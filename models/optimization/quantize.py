"""ONNX Runtime dynamic quantization (INT8) for inference speedup."""

import time
import numpy as np
from pathlib import Path

try:
    import onnxruntime as ort
    from onnxruntime.quantization import quantize_dynamic, QuantType
    HAS_ORT = True
except ImportError:
    HAS_ORT = False

try:
    import mlflow
    HAS_MLFLOW = True
except ImportError:
    HAS_MLFLOW = False

EXPORT_DIR = Path(__file__).parent.parent.parent / "checkpoints" / "onnx"


def quantize_model(
    onnx_path: Path,
    output_path: Path | None = None,
) -> Path:
    """
    Apply dynamic INT8 quantization to an ONNX model.

    Returns path to quantized model.
    """
    if not HAS_ORT:
        raise ImportError("onnxruntime required")

    output_path = output_path or onnx_path.with_name(
        onnx_path.stem + "_quantized.onnx"
    )

    quantize_dynamic(
        str(onnx_path),
        str(output_path),
        weight_type=QuantType.QInt8,
    )

    # Compare sizes
    orig_size = onnx_path.stat().st_size / (1024 * 1024)
    quant_size = output_path.stat().st_size / (1024 * 1024)

    print(f"Quantization complete:")
    print(f"  Original:  {orig_size:.2f} MB")
    print(f"  Quantized: {quant_size:.2f} MB")
    print(f"  Reduction: {(1 - quant_size/orig_size)*100:.1f}%")

    return output_path


def benchmark_inference(
    original_path: Path,
    quantized_path: Path,
    window_size: int = 60,
    input_size: int = 6,
    n_runs: int = 100,
) -> dict:
    """
    Benchmark inference latency before/after quantization.

    Returns dict with timing and speedup metrics.
    """
    dummy_input = np.random.randn(1, window_size, input_size).astype(np.float32)

    # Benchmark original
    sess_orig = ort.InferenceSession(str(original_path))
    times_orig = []
    for _ in range(n_runs):
        start = time.perf_counter()
        sess_orig.run(None, {"input": dummy_input})
        times_orig.append(time.perf_counter() - start)

    # Benchmark quantized
    sess_quant = ort.InferenceSession(str(quantized_path))
    times_quant = []
    for _ in range(n_runs):
        start = time.perf_counter()
        sess_quant.run(None, {"input": dummy_input})
        times_quant.append(time.perf_counter() - start)

    # Verify outputs are close
    out_orig = sess_orig.run(None, {"input": dummy_input})[0]
    out_quant = sess_quant.run(None, {"input": dummy_input})[0]
    max_diff = float(np.max(np.abs(out_orig - out_quant)))

    avg_orig = np.mean(times_orig) * 1000
    avg_quant = np.mean(times_quant) * 1000
    speedup = avg_orig / avg_quant

    results = {
        "original_latency_ms": float(avg_orig),
        "quantized_latency_ms": float(avg_quant),
        "speedup": float(speedup),
        "original_size_mb": float(original_path.stat().st_size / (1024 * 1024)),
        "quantized_size_mb": float(quantized_path.stat().st_size / (1024 * 1024)),
        "max_output_difference": max_diff,
        "n_runs": n_runs,
    }

    print(f"\nBenchmark ({n_runs} runs):")
    print(f"  Original:  {avg_orig:.2f} ms")
    print(f"  Quantized: {avg_quant:.2f} ms")
    print(f"  Speedup:   {speedup:.2f}x")
    print(f"  Max output diff: {max_diff:.6f}")

    # Log to MLflow
    if HAS_MLFLOW:
        try:
            mlflow.log_metrics({
                "original_latency_ms": avg_orig,
                "quantized_latency_ms": avg_quant,
                "quantization_speedup": speedup,
            })
        except Exception:
            pass

    return results


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True, help="Path to ONNX model")
    args = parser.parse_args()

    model_path = Path(args.model)
    quant_path = quantize_model(model_path)
    benchmark_inference(model_path, quant_path)
