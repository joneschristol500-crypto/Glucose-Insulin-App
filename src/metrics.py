"""Metrics for Glucose-Insulin Simulation Results"""

from typing import Tuple
import numpy as np


def compute_metrics(t: np.ndarray, G: np.ndarray) -> dict:
    """
    Compute clinical metrics from glucose trace.
    
    Args:
        t: time array (min)
        G: glucose array (mg/dL)
    
    Returns:
        Dictionary of metrics:
        - tir_70_180: Time in Range 70-180 mg/dL (%)
        - tir_70_140: Time in Range 70-140 mg/dL (%)
        - time_hypo: Time below 70 mg/dL (min)
        - time_hyper: Time above 180 mg/dL (min)
        - time_severe_hypo: Time below 54 mg/dL (min)
        - mean_glucose: Mean glucose (mg/dL)
        - std_glucose: Standard deviation (mg/dL)
        - max_glucose: Maximum glucose (mg/dL)
        - min_glucose: Minimum glucose (mg/dL)
        - auc: Area under curve (mg/dL * min)
        - cv: Coefficient of variation (%)
    """
    dt = t[1] - t[0] if len(t) > 1 else 1.0
    total_time = t[-1] - t[0]
    
    # Time in Range
    tir_70_180 = np.sum((G >= 70) & (G <= 180)) * dt / total_time * 100
    tir_70_140 = np.sum((G >= 70) & (G <= 140)) * dt / total_time * 100
    
    # Time in hypo/hyper
    time_hypo = np.sum(G < 70) * dt
    time_hyper = np.sum(G > 180) * dt
    time_severe_hypo = np.sum(G < 54) * dt
    
    # Statistics
    mean_glucose = np.mean(G)
    std_glucose = np.std(G)
    max_glucose = np.max(G)
    min_glucose = np.min(G)
    auc = np.trapz(G, t)
    cv = (std_glucose / mean_glucose * 100) if mean_glucose > 0 else 0.0
    
    return {
        "tir_70_180": tir_70_180,
        "tir_70_140": tir_70_140,
        "time_hypo": time_hypo,
        "time_hyper": time_hyper,
        "time_severe_hypo": time_severe_hypo,
        "mean_glucose": mean_glucose,
        "std_glucose": std_glucose,
        "max_glucose": max_glucose,
        "min_glucose": min_glucose,
        "auc": auc,
        "cv": cv,
    }


def compute_post_meal_peaks(t: np.ndarray, G: np.ndarray, meal_times: list, 
                            window: float = 180.0) -> list:
    """
    Compute peak glucose after each meal.
    
    Args:
        t: time array (min)
        G: glucose array (mg/dL)
        meal_times: list of meal times (min)
        window: window after meal to search for peak (min)
    
    Returns:
        List of peak glucose values (mg/dL) for each meal
    """
    peaks = []
    
    for meal_time in meal_times:
        # Find indices in window after meal
        mask = (t >= meal_time) & (t <= meal_time + window)
        if np.any(mask):
            peak = np.max(G[mask])
            peaks.append(peak)
        else:
            peaks.append(None)
    
    return peaks

