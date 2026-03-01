"""
LSTM forecasting model with optional attention mechanism.

Multi-layer LSTM with:
- Input projection layer
- 2-3 LSTM layers with dropout
- Optional temporal attention
- Fully connected output head
"""

import torch
import torch.nn as nn
import torch.nn.functional as F

from models.forecaster.config import LSTMConfig


class TemporalAttention(nn.Module):
    """Attention mechanism over LSTM hidden states."""

    def __init__(self, hidden_size: int):
        super().__init__()
        self.attention = nn.Linear(hidden_size, 1)

    def forward(self, lstm_output: torch.Tensor) -> torch.Tensor:
        """
        Args:
            lstm_output: [batch, seq_len, hidden_size]
        Returns:
            context: [batch, hidden_size]
        """
        scores = self.attention(lstm_output).squeeze(-1)  # [batch, seq_len]
        weights = F.softmax(scores, dim=1)  # [batch, seq_len]
        context = torch.bmm(weights.unsqueeze(1), lstm_output).squeeze(1)  # [batch, hidden_size]
        return context


class LSTMForecaster(nn.Module):
    """LSTM-based time-series forecasting model."""

    def __init__(self, config: LSTMConfig | None = None, horizon: int = 12):
        super().__init__()
        self.config = config or LSTMConfig()
        self.horizon = horizon

        # Input projection
        self.input_proj = nn.Linear(self.config.input_size, self.config.hidden_size)

        # LSTM layers
        self.lstm = nn.LSTM(
            input_size=self.config.hidden_size,
            hidden_size=self.config.hidden_size,
            num_layers=self.config.num_layers,
            dropout=self.config.dropout if self.config.num_layers > 1 else 0,
            batch_first=True,
        )

        # Attention
        self.use_attention = self.config.use_attention
        if self.use_attention:
            self.attention = TemporalAttention(self.config.hidden_size)

        # Output head
        self.dropout = nn.Dropout(self.config.dropout)
        self.output_head = nn.Sequential(
            nn.Linear(self.config.hidden_size, self.config.hidden_size // 2),
            nn.ReLU(),
            nn.Dropout(self.config.dropout),
            nn.Linear(self.config.hidden_size // 2, self.horizon * self.config.output_size),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: [batch, window_size, input_size]
        Returns:
            predictions: [batch, horizon]
        """
        # Project input
        x = self.input_proj(x)  # [batch, seq_len, hidden_size]

        # LSTM
        lstm_out, (h_n, c_n) = self.lstm(x)  # lstm_out: [batch, seq_len, hidden_size]

        # Get representation
        if self.use_attention:
            context = self.attention(lstm_out)  # [batch, hidden_size]
        else:
            context = lstm_out[:, -1, :]  # Last hidden state

        # Predict
        context = self.dropout(context)
        out = self.output_head(context)  # [batch, horizon]

        return out
