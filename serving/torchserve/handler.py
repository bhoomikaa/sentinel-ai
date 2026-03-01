"""
Custom TorchServe handler for Sentinel AI forecasting model.

Handles: initialize, preprocess, inference, postprocess
"""

import json
import torch
import numpy as np
from ts.torch_handler.base_handler import BaseHandler


class ForecastHandler(BaseHandler):
    """Custom handler for time-series forecasting inference."""

    def initialize(self, context):
        """Load model and setup."""
        super().initialize(context)
        self.initialized = True

    def preprocess(self, data):
        """Parse input JSON to tensor.

        Expected input format:
        {
            "instances": [[...window_size x input_size...]]
        }
        """
        inputs = []
        for row in data:
            body = row.get("body", row)
            if isinstance(body, (bytes, bytearray)):
                body = json.loads(body)

            instances = body.get("instances", [body.get("data", [])])
            tensor = torch.tensor(instances, dtype=torch.float32)
            if tensor.dim() == 2:
                tensor = tensor.unsqueeze(0)  # Add batch dim
            inputs.append(tensor)

        return torch.cat(inputs, dim=0)

    def inference(self, data):
        """Run model forward pass."""
        with torch.no_grad():
            predictions = self.model(data)
        return predictions

    def postprocess(self, data):
        """Convert tensor to JSON response."""
        predictions = data.numpy().tolist()
        return [json.dumps({"predictions": predictions})]
