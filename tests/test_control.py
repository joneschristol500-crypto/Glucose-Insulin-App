"""Tests for control.py"""

import pytest
import numpy as np
from src.control import BasalBolusController, PIDController, BasalBolusParams, PIDParams


def test_basal_bolus_controller():
    """Test basal-bolus controller"""
    params = BasalBolusParams(basal_rate=0.5)
    meal_schedule = [(60, 50)]
    controller = BasalBolusController(params, meal_schedule)
    
    state = np.array([100.0, 0.0, 10.0])
    U = controller(0.0, state)
    assert U >= 0.0
    assert U == params.basal_rate  # Should be basal at t=0


def test_pid_controller():
    """Test PID controller"""
    params = PIDParams(Kp=0.1, Ki=0.01, Kd=0.5, setpoint=100.0)
    controller = PIDController(params)
    
    # Test at setpoint
    state = np.array([100.0, 0.0, 10.0])
    U = controller(0.0, state)
    assert U >= 0.0
    assert U <= params.U_max
    
    # Test above setpoint (should increase insulin)
    state_high = np.array([150.0, 0.0, 10.0])
    U_high = controller(1.0, state_high)
    assert U_high > U  # Should be higher


def test_pid_reset():
    """Test PID controller reset"""
    params = PIDParams()
    controller = PIDController(params)
    
    state = np.array([150.0, 0.0, 10.0])
    controller(0.0, state)
    controller(1.0, state)
    
    controller.reset()
    assert controller.integral_error == 0.0
    assert controller.prev_error == 0.0
    assert controller.prev_time is None

