"""Export PyTorch model to ONNX format."""

import torch
import numpy as np
from pathlib import Path

try:
    import onnx
    import onnxruntime as ort
    HAS_ONNX = True
except ImportError:
    HAS_ONNX = False

try:
    import mlflow
    HAS_MLFLOW = True
except ImportError:
    HAS_MLFLOW = False

from models.forecaster.lstm_model import LSTMForecaster
from models.forecaster.transformer_model import TransformerForecaster
from models.forecaster.config import LSTMConfig, TransformerConfig

EXPORT_DIR = Path(__file__).parent.parent.parent / "checkpoints" / "onnx"


def export_to_onnx(
    model: torch.nn.Module,
    window_size: int = 60,
    input_size: int = 6,
    output_path: Path | None = None,
    model_name: str = "forecaster",
) -> Path:
    """
    Export a PyTorch model to ONNX format.

    Args:
        model: Trained PyTorch model
        window_size: Input sequence length
        input_size: Number of input features
        output_path: Where to save the ONNX model
        model_name: Name for the exported model

    Returns:
        Path to the saved ONNX model
    """
    if not HAS_ONNX:
        raise ImportError("onnx and onnxruntime required")

    output_path = output_path or EXPORT_DIR / f"{model_name}.onnx"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    model.eval()

    # Create dummy input
    dummy_input = torch.randn(1, window_size, input_size)

    # Export
    torch.onnx.export(
        model,
        dummy_input,
        str(output_path),
        export_params=True,
        opset_version=14,
        do_constant_folding=True,
        input_names=["input"],
        output_names=["output"],
        dynamic_axes={
            "input": {0: "batch_size"},
            "output": {0: "batch_size"},
        },
    )

    # Verify
    onnx_model = onnx.load(str(output_path))
    onnx.checker.check_model(onnx_model)

    # Verify numerical equivalence
    ort_session = ort.InferenceSession(str(output_path))
    with torch.no_grad():
        torch_output = model(dummy_input).numpy()

    ort_output = ort_session.run(None, {"input": dummy_input.numpy()})[0]

    max_diff = np.max(np.abs(torch_output - ort_output))
    print(f"ONNX export successful: {output_path.name}")
    print(f"  Max numerical difference: {max_diff:.8f}")
    assert max_diff < 1e-4, f"Numerical mismatch: {max_diff}"

    # Log to MLflow
    if HAS_MLFLOW:
        try:
            mlflow.log_artifact(str(output_path))
        except Exception:
            pass

    return output_path


def load_and_export(checkpoint_path: Path, model_type: str = "lstm") -> Path:
    """Load a checkpoint and export to ONNX."""
    checkpoint = torch.load(checkpoint_path, map_location="cpu")

    config = checkpoint.get("config")
    if model_type == "lstm":
        model = LSTMForecaster(horizon=config.horizon if config else 12)
    else:
        model = TransformerForecaster(horizon=config.horizon if config else 12)

    model.load_state_dict(checkpoint["model_state_dict"])
    return export_to_onnx(model, model_name=f"{model_type}_forecaster")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", required=True, help="Path to PyTorch checkpoint")
    parser.add_argument("--model", default="lstm", choices=["lstm", "transformer"])
    args = parser.parse_args()

    load_and_export(Path(args.checkpoint), args.model)
