"""
Transformer encoder-based time-series forecasting model.

Architecture:
- Positional encoding
- Multi-head self-attention layers
- Feed-forward network
- Output projection
"""

import math
import torch
import torch.nn as nn

from models.forecaster.config import TransformerConfig


class PositionalEncoding(nn.Module):
    """Sinusoidal positional encoding for transformer input."""

    def __init__(self, d_model: int, max_len: int = 512, dropout: float = 0.1):
        super().__init__()
        self.dropout = nn.Dropout(p=dropout)

        pe = torch.zeros(max_len, d_model)
        position = torch.arange(0, max_len, dtype=torch.float).unsqueeze(1)
        div_term = torch.exp(torch.arange(0, d_model, 2).float() * (-math.log(10000.0) / d_model))

        pe[:, 0::2] = torch.sin(position * div_term)
        pe[:, 1::2] = torch.cos(position * div_term)
        pe = pe.unsqueeze(0)  # [1, max_len, d_model]

        self.register_buffer("pe", pe)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: [batch, seq_len, d_model]
        """
        x = x + self.pe[:, :x.size(1)]
        return self.dropout(x)


class TransformerForecaster(nn.Module):
    """Transformer encoder-based time-series forecaster."""

    def __init__(self, config: TransformerConfig | None = None, horizon: int = 12):
        super().__init__()
        self.config = config or TransformerConfig()
        self.horizon = horizon

        # Input projection to d_model dimensions
        self.input_proj = nn.Linear(self.config.input_size, self.config.d_model)

        # Positional encoding
        self.pos_encoder = PositionalEncoding(
            self.config.d_model,
            max_len=self.config.max_seq_len,
            dropout=self.config.dropout,
        )

        # Transformer encoder
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=self.config.d_model,
            nhead=self.config.nhead,
            dim_feedforward=self.config.dim_feedforward,
            dropout=self.config.dropout,
            batch_first=True,
            activation="gelu",
        )
        self.transformer_encoder = nn.TransformerEncoder(
            encoder_layer,
            num_layers=self.config.num_encoder_layers,
        )

        # Output head
        self.output_head = nn.Sequential(
            nn.Linear(self.config.d_model, self.config.d_model // 2),
            nn.GELU(),
            nn.Dropout(self.config.dropout),
            nn.Linear(self.config.d_model // 2, self.horizon * self.config.output_size),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: [batch, window_size, input_size]
        Returns:
            predictions: [batch, horizon]
        """
        # Project input
        x = self.input_proj(x)  # [batch, seq_len, d_model]

        # Add positional encoding
        x = self.pos_encoder(x)

        # Transformer encoder
        encoded = self.transformer_encoder(x)  # [batch, seq_len, d_model]

        # Use the last token's representation for prediction
        last_token = encoded[:, -1, :]  # [batch, d_model]

        # Predict
        out = self.output_head(last_token)  # [batch, horizon]

        return out
