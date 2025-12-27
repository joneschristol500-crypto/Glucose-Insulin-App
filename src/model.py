"""Glucose-Insulin Dynamical Model"""

from dataclasses import dataclass
from typing import List, Tuple
import numpy as np


@dataclass
class ModelParams:
    """Model parameters for glucose-insulin dynamics"""
    # Glucose dynamics
    p1: float = 0.01  # Glucose effectiveness (1/min)
    p2: float = 0.025  # Insulin sensitivity (1/min per mU/L)
    p3: float = 0.00001  # Rate of glucose appearance from meals (mg/dL per min per g carb)
    
    # Insulin dynamics
    n: float = 0.15  # Insulin clearance rate (1/min)
    gamma: float = 0.3  # Insulin action delay parameter (1/min)
    
    # Basal values
    Gb: float = 90.0  # Basal glucose (mg/dL)
    Ib: float = 10.0  # Basal insulin (mU/L)
    
    # Meal absorption
    meal_absorption_rate: float = 0.05  # Rate constant for meal absorption (1/min)
    meal_delay: float = 15.0  # Delay before meal absorption starts (min)
    
    def validate(self):
        """Validate parameters are within safe bounds"""
        assert self.p1 > 0, "p1 must be positive"
        assert self.p2 > 0, "p2 must be positive"
        assert self.p3 > 0, "p3 must be positive"
        assert self.n > 0, "n must be positive"
        assert self.gamma > 0, "gamma must be positive"
        assert self.Gb > 0, "Gb must be positive"
        assert self.Ib >= 0, "Ib must be non-negative"
        assert self.meal_absorption_rate > 0, "meal_absorption_rate must be positive"
        assert self.meal_delay >= 0, "meal_delay must be non-negative"


@dataclass
class InitialConditions:
    """Initial conditions for simulation"""
    G0: float = 90.0  # Initial glucose (mg/dL)
    X0: float = 0.0  # Initial insulin action (1/min)
    I0: float = 10.0  # Initial insulin (mU/L)
    
    def to_array(self) -> np.ndarray:
        """Convert to state vector [G, X, I]"""
        return np.array([self.G0, self.X0, self.I0])


def dstate_dt(t: float, state: np.ndarray, params: ModelParams, 
              meal_disturbance: float, insulin_input: float) -> np.ndarray:
    """
    ODE right-hand side for glucose-insulin dynamics.
    
    State vector: [G, X, I]
    - G: blood glucose (mg/dL)
    - X: insulin action (1/min)
    - I: plasma insulin (mU/L)
    
    Args:
        t: time (min)
        state: [G, X, I]
        params: model parameters
        meal_disturbance: meal glucose appearance rate D(t) (mg/dL/min)
        insulin_input: insulin infusion rate U(t) (mU/L/min)
    
    Returns:
        dstate/dt: [dG/dt, dX/dt, dI/dt]
    """
    G, X, I = state
    
    # Glucose dynamics: dG/dt = -p1*G - X*G + p3*D(t) + p1*Gb
    dG_dt = -params.p1 * G - X * G + params.p3 * meal_disturbance + params.p1 * params.Gb
    
    # Insulin action: dX/dt = -gamma*X + p2*(I - Ib)
    dX_dt = -params.gamma * X + params.p2 * (I - params.Ib)
    
    # Insulin dynamics: dI/dt = -n*I + U(t)
    dI_dt = -params.n * I + insulin_input
    
    return np.array([dG_dt, dX_dt, dI_dt])


def meal_disturbance(t: float, meal_schedule: List[Tuple[float, float]], 
                     params: ModelParams) -> float:
    """
    Compute meal disturbance D(t) from meal schedule.
    
    Uses exponential absorption model: each meal contributes an exponential
    decay starting after meal_delay.
    
    Args:
        t: current time (min)
        meal_schedule: list of (time_min, carbs_g) tuples
        params: model parameters
    
    Returns:
        D(t): total meal glucose appearance rate (mg/dL/min)
    """
    D_total = 0.0
    
    for meal_time, carbs_g in meal_schedule:
        if t >= meal_time + params.meal_delay:
            # Exponential absorption: peak at meal_time + delay, then decay
            tau = t - (meal_time + params.meal_delay)
            if tau >= 0:
                # Normalized absorption curve (integrates to carbs_g over time)
                absorption = carbs_g * params.meal_absorption_rate * np.exp(-params.meal_absorption_rate * tau)
                D_total += absorption
    
    return max(0.0, D_total)  # Ensure non-negative

