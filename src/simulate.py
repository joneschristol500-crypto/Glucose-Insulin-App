"""Simulation Runner for Glucose-Insulin System"""

from typing import Optional, Callable, Tuple
import numpy as np
from scipy.integrate import solve_ivp

from .model import ModelParams, InitialConditions, dstate_dt, meal_disturbance
from .control import BasalBolusController, PIDController


def simulate(
    params: ModelParams,
    initial_conditions: InitialConditions,
    duration: float = 1440.0,  # 24 hours default
    dt: float = 1.0,
    meal_schedule: Optional[list] = None,
    controller: Optional[Callable] = None,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Run simulation of glucose-insulin dynamics.
    
    Args:
        params: model parameters
        initial_conditions: initial state
        duration: simulation duration (min)
        dt: output time step (min)
        meal_schedule: list of (time_min, carbs_g) tuples, or None
        controller: controller function controller(t, state) -> U(t), or None for open-loop
    
    Returns:
        t: time array (min)
        G: glucose array (mg/dL)
        X: insulin action array (1/min)
        I: insulin array (mU/L)
        U: insulin input array (mU/L/min)
        D: meal disturbance array (mg/dL/min)
    """
    if meal_schedule is None:
        meal_schedule = []
    
    params.validate()
    
    # Time grid for output
    t_eval = np.arange(0, duration + dt, dt)
    
    # Reset controller if PID
    if isinstance(controller, PIDController):
        controller.reset()
    
    # Store controller state for PID (needed for proper state tracking)
    controller_state = {"prev_time": None}
    
    # ODE wrapper function
    def ode_wrapper(t, state):
        # Compute meal disturbance
        D_t = meal_disturbance(t, meal_schedule, params)
        
        # Compute insulin input
        if controller is not None:
            # For PID, we need to track time properly
            if isinstance(controller, PIDController):
                if controller_state["prev_time"] is not None:
                    # Update controller's internal time tracking
                    controller.prev_time = controller_state["prev_time"]
                U_t = controller(t, state)
                controller_state["prev_time"] = t
            else:
                U_t = controller(t, state)
        else:
            U_t = 0.0  # Open-loop
        
        return dstate_dt(t, state, params, D_t, U_t)
    
    # Solve ODE
    sol = solve_ivp(
        ode_wrapper,
        [0, duration],
        initial_conditions.to_array(),
        t_eval=t_eval,
        method='RK45',
        rtol=1e-6,
        atol=1e-8,
    )
    
    t = sol.t
    state_trajectory = sol.y
    G = state_trajectory[0, :]
    X = state_trajectory[1, :]
    I = state_trajectory[2, :]
    
    # Reset controller and recompute U(t) and D(t) arrays sequentially
    # This ensures PID controller state is correct
    if isinstance(controller, PIDController):
        controller.reset()
    
    U = np.zeros_like(t)
    D = np.zeros_like(t)
    
    for i, t_i in enumerate(t):
        state_i = state_trajectory[:, i]
        D[i] = meal_disturbance(t_i, meal_schedule, params)
        if controller is not None:
            U[i] = controller(t_i, state_i)
        else:
            U[i] = 0.0
    
    return t, G, X, I, U, D


def run_scenario(
    params: ModelParams,
    initial_conditions: InitialConditions,
    meal_schedule: list,
    controller_type: str = "open-loop",
    controller_params: Optional[dict] = None,
    duration: float = 1440.0,
    dt: float = 1.0,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Convenience function to run a scenario with preset controller.
    
    Args:
        params: model parameters
        initial_conditions: initial state
        meal_schedule: list of (time_min, carbs_g) tuples
        controller_type: "open-loop", "basal-bolus", or "pid"
        controller_params: parameters for controller (dict)
        duration: simulation duration (min)
        dt: output time step (min)
    
    Returns:
        t, G, X, I, U, D arrays
    """
    controller = None
    
    if controller_type == "basal-bolus":
        from .control import BasalBolusParams, BasalBolusController
        if controller_params is None:
            controller_params = {}
        bb_params = BasalBolusParams(**controller_params)
        controller = BasalBolusController(bb_params, meal_schedule)
    
    elif controller_type == "pid":
        from .control import PIDParams, PIDController
        if controller_params is None:
            controller_params = {}
        pid_params = PIDParams(**controller_params)
        controller = PIDController(pid_params)
    
    return simulate(
        params=params,
        initial_conditions=initial_conditions,
        duration=duration,
        dt=dt,
        meal_schedule=meal_schedule,
        controller=controller,
    )

