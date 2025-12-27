"""Tests for model.py"""

import pytest
import numpy as np
from src.model import ModelParams, InitialConditions, dstate_dt, meal_disturbance


def test_model_params_validation():
    """Test parameter validation"""
    params = ModelParams()
    params.validate()  # Should not raise
    
    # Test invalid parameter
    params.p1 = -1.0
    with pytest.raises(AssertionError):
        params.validate()


def test_initial_conditions():
    """Test initial conditions conversion"""
    ic = InitialConditions(G0=100.0, X0=0.5, I0=15.0)
    state = ic.to_array()
    assert np.allclose(state, [100.0, 0.5, 15.0])


def test_ode_rhs():
    """Test ODE right-hand side"""
    params = ModelParams()
    state = np.array([90.0, 0.0, 10.0])
    D = 0.0
    U = 0.0
    
    dstate = dstate_dt(0.0, state, params, D, U)
    assert len(dstate) == 3
    assert not np.any(np.isnan(dstate))


def test_meal_disturbance():
    """Test meal disturbance function"""
    params = ModelParams()
    meal_schedule = [(30, 50)]  # 50g carbs at 30 min
    
    # Before meal
    D_before = meal_disturbance(20.0, meal_schedule, params)
    assert D_before == 0.0
    
    # After meal (with delay)
    D_after = meal_disturbance(50.0, meal_schedule, params)
    assert D_after >= 0.0

