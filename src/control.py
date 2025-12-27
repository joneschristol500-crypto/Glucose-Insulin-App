"""Control Algorithms for Glucose-Insulin System"""

from dataclasses import dataclass
from typing import Optional, Callable
import numpy as np


@dataclass
class BasalBolusParams:
    """Parameters for basal-bolus controller"""
    basal_rate: float = 0.5  # Basal insulin rate (mU/L/min)
    carb_ratio: float = 15.0  # grams carb per unit insulin
    correction_factor: float = 50.0  # mg/dL per unit insulin
    target_glucose: float = 100.0  # Target glucose (mg/dL)
    meal_bolus_time_window: float = 30.0  # Window before meal to give bolus (min)


@dataclass
class PIDParams:
    """Parameters for PID controller"""
    Kp: float = 0.1  # Proportional gain
    Ki: float = 0.01  # Integral gain
    Kd: float = 0.5  # Derivative gain
    setpoint: float = 100.0  # Target glucose (mg/dL)
    U_max: float = 2.0  # Maximum insulin rate (mU/L/min)
    U_min: float = 0.0  # Minimum insulin rate (mU/L/min)
    anti_windup: bool = True  # Enable integral anti-windup


class BasalBolusController:
    """Basal-bolus insulin controller"""
    
    def __init__(self, params: BasalBolusParams, meal_schedule: list):
        self.params = params
        self.meal_schedule = meal_schedule  # List of (time, carbs_g) tuples
        self.bolus_given = set()  # Track which meals already got bolus
    
    def __call__(self, t: float, state: np.ndarray) -> float:
        """
        Compute insulin rate at time t.
        
        Args:
            t: current time (min)
            state: [G, X, I] current state
        
        Returns:
            U(t): insulin rate (mU/L/min)
        """
        G = state[0]
        
        # Basal rate
        U = self.params.basal_rate
        
        # Check for meal bolus
        for meal_time, carbs_g in self.meal_schedule:
            bolus_time = meal_time - self.params.meal_bolus_time_window
            
            if bolus_time <= t < bolus_time + 5.0 and meal_time not in self.bolus_given:
                # Calculate bolus: carb bolus + correction bolus
                carb_bolus = carbs_g / self.params.carb_ratio
                correction_bolus = max(0, (G - self.params.target_glucose) / self.params.correction_factor)
                bolus_units = carb_bolus + correction_bolus
                
                # Convert bolus units to rate over 5 minutes
                U += bolus_units / 5.0
                self.bolus_given.add(meal_time)
        
        return max(0.0, U)


class PIDController:
    """PID closed-loop controller for glucose"""
    
    def __init__(self, params: PIDParams):
        self.params = params
        self.integral_error = 0.0
        self.prev_error = 0.0
        self.prev_time = None
    
    def __call__(self, t: float, state: np.ndarray) -> float:
        """
        Compute PID control output.
        
        Args:
            t: current time (min)
            state: [G, X, I] current state
        
        Returns:
            U(t): insulin rate (mU/L/min)
        """
        G = state[0]
        error = G - self.params.setpoint
        
        # Proportional term
        P = self.params.Kp * error
        
        # Integral term (with anti-windup)
        dt = 0.1  # Assume small time step
        if self.prev_time is not None:
            dt = t - self.prev_time
        
        self.integral_error += error * dt
        
        if self.params.anti_windup:
            # Clamp integral to prevent windup
            max_integral = (self.params.U_max - P) / self.params.Ki if self.params.Ki > 0 else 0
            min_integral = (self.params.U_min - P) / self.params.Ki if self.params.Ki > 0 else 0
            self.integral_error = np.clip(self.integral_error, min_integral, max_integral)
        
        I = self.params.Ki * self.integral_error
        
        # Derivative term
        if self.prev_time is not None and dt > 0:
            D = self.params.Kd * (error - self.prev_error) / dt
        else:
            D = 0.0
        
        # PID output
        U = P + I + D
        
        # Clamp to safe bounds
        U = np.clip(U, self.params.U_min, self.params.U_max)
        
        # Update for next iteration
        self.prev_error = error
        self.prev_time = t
        
        return max(0.0, U)
    
    def reset(self):
        """Reset controller state"""
        self.integral_error = 0.0
        self.prev_error = 0.0
        self.prev_time = None

