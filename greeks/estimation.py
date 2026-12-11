import numpy as np
import plotly.graph_objects as go
from core.parameters import OptionParameters
from simulation.antithetic import *
from simulation.sobol import sobol_pricing
from core.black_scholes import black_scholes_pricing, black_scholes_greek

def calculate_price(
    pricing_function,
    params,
    n_simulations,
    option_type,
    Z,
    seed
):
    """
    Adapter l'appel selon la méthode de pricing.
    Sobol génère ses propres nombres quasi-aléatoires.
    """

    if pricing_function == sobol_pricing:
        return pricing_function(
            params,
            n_simulations,
            option_type,
            seed=seed
        )

    return pricing_function(
        params,
        n_simulations,
        option_type,
        Z=Z,
        seed=seed
    )



def estimate_delta(pricing_function, params, n_simulations,
                   option_type, h,Z=None, seed=42):

    if pricing_function == black_scholes_pricing:
        return black_scholes_greek("delta", params, option_type)

    # Générer Z uniquement si aucun vecteur n'est fourni
    if Z is None:
        rng = np.random.default_rng(seed)
        Z = rng.standard_normal(n_simulations)

    params_up = OptionParameters(
        params.S0 + h,
        params.K,
        params.r,
        params.sigma,
        params.T
    )

    params_down = OptionParameters(
        params.S0 - h,
        params.K,
        params.r,
        params.sigma,
        params.T
    )

    # Utiliser le même Z pour les deux prix
    V_up = calculate_price(
        pricing_function, params_up, n_simulations,option_type, Z, seed
    )

    V_down = calculate_price(
        pricing_function, params_down, n_simulations,option_type, Z, seed
    )

    # Différences finies centrées
    delta = (V_up - V_down) / (2 * h)

    return delta




def estimate_gamma(pricing_function, params, n_simulations,
                   option_type, h,Z=None, seed=42):

    if pricing_function == black_scholes_pricing:
        return black_scholes_greek("gamma", params, option_type)

    if Z is None:
        rng = np.random.default_rng(seed)
        Z = rng.standard_normal(n_simulations)

    params_up = OptionParameters(
        params.S0 + h,
        params.K,
        params.r,
        params.sigma,
        params.T
    )

    params_down = OptionParameters(
        params.S0 - h,
        params.K,
        params.r,
        params.sigma,
        params.T
    )

    # Calculer les trois prix avec le même Z
    V_up = calculate_price(
    pricing_function, params_up, n_simulations,option_type, Z, seed
)

    V = calculate_price(
        pricing_function, params, n_simulations,option_type, Z, seed
)

    V_down = calculate_price(
        pricing_function, params_down, n_simulations,option_type, Z, seed
)

    # Différences finies centrées d'ordre 2
    gamma = (V_up - 2 * V + V_down) / (h**2)

    return gamma

def estimate_vega(pricing_function, params, n_simulations,
                  option_type, h,Z=None, seed=42):

    if pricing_function == black_scholes_pricing:
        return black_scholes_greek("vega", params, option_type)

    if Z is None:
        rng = np.random.default_rng(seed)
        Z = rng.standard_normal(n_simulations)

    params_up = OptionParameters(
        params.S0,
        params.K,
        params.r,
        params.sigma + h,
        params.T
    )

    params_down = OptionParameters(
        params.S0,
        params.K,
        params.r,
        params.sigma - h,
        params.T
    )

    V_up = calculate_price(
        pricing_function, params_up, n_simulations,option_type, Z, seed
)

    V_down = calculate_price(
        pricing_function, params_down, n_simulations,option_type, Z, seed
)

    vega = (V_up - V_down) / (2 * h)

    return vega


def estimate_theta(pricing_function, params, n_simulations,
                   option_type, h,Z=None, seed=42):

    if pricing_function == black_scholes_pricing:
        return black_scholes_greek("theta", params, option_type)

    if params.T <= h:
        raise ValueError("h doit être inférieur à T.")

    if Z is None:
        rng = np.random.default_rng(seed)
        Z = rng.standard_normal(n_simulations)

    params_up = OptionParameters(
        params.S0,
        params.K,
        params.r,
        params.sigma,
        params.T + h
    )

    params_down = OptionParameters(
        params.S0,
        params.K,
        params.r,
        params.sigma,
        params.T - h
    )

    # Même Z pour les deux maturités
    V_up = calculate_price(
        pricing_function, params_up, n_simulations,option_type, Z, seed
)

    V_down = calculate_price(
        pricing_function, params_down, n_simulations,option_type, Z, seed
)

    # Convention financière : Theta = -dV/dT
    theta = -(V_up - V_down) / (2 * h)

    return theta

def estimate_rho(pricing_function, params, n_simulations,
                 option_type, h,Z=None, seed=42):

    if pricing_function == black_scholes_pricing:
        return black_scholes_greek("rho", params, option_type)

    if Z is None:
        rng = np.random.default_rng(seed)
        Z = rng.standard_normal(n_simulations)

    params_up = OptionParameters(
        params.S0,
        params.K,
        params.r + h,
        params.sigma,
        params.T
    )

    params_down = OptionParameters(
        params.S0,
        params.K,
        params.r - h,
        params.sigma,
        params.T
    )

    V_up = calculate_price(
        pricing_function, params_up, n_simulations,option_type, Z, seed
)

    V_down = calculate_price(
        pricing_function, params_down, n_simulations,option_type, Z, seed
)

    rho = (V_up - V_down) / (2 * h)

    return rho





def plot_greek_curve(greek_function, pricing_function, params,
                     n_simulations, option_type, h, title, ylabel,
                     seed=42):

    S_values = np.linspace(
        params.S0 * 0.7,
        params.S0 * 1.3,
        50
    )

    greek_values = []

    # Générer Z une seule fois pour toute la courbe
    rng = np.random.default_rng(seed)
    Z = rng.standard_normal(n_simulations)

    for S in S_values:

        params_temp = OptionParameters(
            S,
            params.K,
            params.r,
            params.sigma,
            params.T
        )

        # Pas adapté au prix du sous-jacent pour Delta et Gamma
        h_temp = S * 0.001 if h is None else h

        greek = greek_function(
            pricing_function,
            params_temp,
            n_simulations,
            option_type,
            h_temp,
            Z,
            seed
        )

        greek_values.append(greek)

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=S_values,
        y=greek_values,
        mode="lines+markers",
        name=f"{ylabel} {option_type.upper()}",
        line=dict(width=2)
    ))

    fig.update_layout(
        title=title,
        xaxis_title="Underlying Price (S)",
        yaxis_title=ylabel,
        template="plotly_white",
        hovermode="x unified"
    )

    return fig





# =====================================================
# 1. DELTA CURVE
# =====================================================

def plot_delta_curve(pricing_function, params, n_simulations,
                     option_type, h=None, seed=42):

    return plot_greek_curve(
        estimate_delta,
        pricing_function,
        params,
        n_simulations,
        option_type,
        h,
        "Delta Sensitivity Curve",
        "Delta",
        seed
    )

# =====================================================
# 2. GAMMA CURVE
# =====================================================

def plot_gamma_curve(pricing_function, params, n_simulations,
                     option_type, h=None, seed=42):

    return plot_greek_curve(
        estimate_gamma,
        pricing_function,
        params,
        n_simulations,
        option_type,
        h,
        "Gamma Sensitivity Curve",
        "Gamma",
        seed
    )

# =====================================================
# 3. VEGA CURVE
# =====================================================

def plot_vega_curve(pricing_function, params, n_simulations,
                    option_type, h=0.001, seed=42):

    return plot_greek_curve(
        estimate_vega,
        pricing_function,
        params,
        n_simulations,
        option_type,
        h,
        "Vega Sensitivity Curve",
        "Vega",
        seed
    )

# =====================================================
# 4. THETA CURVE
# =====================================================

def plot_theta_curve(pricing_function, params, n_simulations,
                     option_type, h=1/365, seed=42):

    return plot_greek_curve(
        estimate_theta,
        pricing_function,
        params,
        n_simulations,
        option_type,
        h,
        "Theta Sensitivity Curve",
        "Theta",
        seed
    )


# =====================================================
# 5. RHO CURVE
# =====================================================

def plot_rho_curve(pricing_function, params, n_simulations,
                   option_type, h=0.0001, seed=42):

    return plot_greek_curve(
        estimate_rho,
        pricing_function,
        params,
        n_simulations,
        option_type,
        h,
        "Rho Sensitivity Curve",
        "Rho",
        seed
    )


#Greek	Paramètre perturbé	Pas
#Delta	\(S_0\)	\(0.001*S_0\)
#Gamma	\(S_0\)	\(0.001*S_0\)
#Vega	\(\sigma\)	0.001
#Theta	\(T\)	1/365
#Rho	\(r\)	0.0001



