"""Model hyperparameters for time-series forecasting."""

from dataclasses import dataclass


@dataclass
class LSTMConfig:
    input_size: int = 6       # Number of input features (cpu, mem, disk, net, lat, err)
    hidden_size: int = 128
    num_layers: int = 2
    dropout: float = 0.2
    output_size: int = 1      # Predict one metric at a time
    use_attention: bool = True


@dataclass
class TransformerConfig:
    input_size: int = 6
    d_model: int = 128
    nhead: int = 8
    num_encoder_layers: int = 3
    dim_feedforward: int = 256
    dropout: float = 0.1
    output_size: int = 1
    max_seq_len: int = 512


@dataclass
class TrainingConfig:
    model_type: str = "lstm"         # "lstm" or "transformer"
    window_size: int = 60            # Input window (60 timesteps)
    horizon: int = 12                # Predict next 12 timesteps
    target_metric: str = "cpu"       # Which metric to predict
    batch_size: int = 64
    learning_rate: float = 1e-3
    weight_decay: float = 1e-5
    max_epochs: int = 50
    patience: int = 7                # Early stopping patience
    grad_clip: float = 1.0
    scheduler: str = "cosine"        # "cosine" or "step"
    device: str = "cpu"              # "cpu" or "cuda"
    data_source: str = "combined"    # "psm", "smd", "nab", "combined"
    mlflow_experiment: str = "sentinel-forecaster"
