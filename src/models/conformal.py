"""
Split Conformal Prediction Engine.
Computes non-conformity scores on a dedicated calibration fold
to produce rigorous 90% uncertainty prediction intervals (p05, p50, p95)
with finite-sample marginal coverage guarantees.
"""

import numpy as np
import pandas as pd
from typing import Tuple, Dict, Any

class SplitConformalPredictor:
    def __init__(self, coverage_level: float = 0.90):
        self.coverage_level = coverage_level
        self.alpha = 1.0 - coverage_level # 0.10 for 90%
        self.q_hat: float = 0.5 # Default non-conformity quantile
        
    def calibrate(self, y_true: np.ndarray, y_pred_point: np.ndarray):
        r"""
        Computes non-conformity scores: s_i = |y_i - \hat{y}_i|
        Finds the (1 - \alpha) empirical quantile.
        """
        residuals = np.abs(y_true - y_pred_point)
        n = len(residuals)
        if n == 0:
            self.q_hat = 0.5
            return
            
        # Conformal finite-sample adjusted quantile
        quantile_val = np.ceil((n + 1) * (1.0 - self.alpha)) / n
        quantile_val = min(1.0, max(0.0, quantile_val))
        self.q_hat = float(np.quantile(residuals, quantile_val, method="higher"))
        
    def predict_intervals(self, y_pred_point: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Returns (p05, p50, p95) prediction intervals.
        p05 = y_pred - q_hat
        p50 = y_pred
        p95 = y_pred + q_hat
        """
        p50 = y_pred_point
        p05 = np.maximum(0.0, p50 - self.q_hat)
        p95 = p50 + self.q_hat
        return p05, p50, p95
        
    def evaluate_coverage(self, y_true: np.ndarray, p05: np.ndarray, p95: np.ndarray) -> Dict[str, float]:
        """Calculates empirical coverage percentage and average interval width."""
        covered = (y_true >= p05) & (y_true <= p95)
        coverage_pct = float(np.mean(covered) * 100.0)
        avg_width = float(np.mean(p95 - p05))
        return {
            "coverage_pct": round(coverage_pct, 2),
            "avg_width_m": round(avg_width, 3),
            "target_coverage_pct": round(self.coverage_level * 100.0, 1)
        }
