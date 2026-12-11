import numpy as np
from core.pricing import calculate_payoff

def control_variate_pricing(params, n_simulations,option_type,Z=None,seed=42):
    """
    Utiliser le prix final du sous-jacent comme variable de contrôle.
    """
    if Z is None:
        rng = np.random.default_rng(seed)
        Z = rng.standard_normal(n_simulations)

    # Simuler les prix à maturité
    ST = params.S0 * np.exp(
        (params.r - params.sigma**2 / 2) * params.T
        + params.sigma * np.sqrt(params.T) * Z
    )

    # Calculer les payoffs
    payoffs = calculate_payoff(ST, params.K, option_type)

    # Espérance théorique du prix final
    expected_ST = params.S0 * np.exp(params.r * params.T)

    # Calculer le coefficient optimal beta
    beta = np.cov(payoffs, ST, ddof=1)[0, 1] / np.var(ST, ddof=1)

    # Corriger les payoffs
    adjusted_payoffs = payoffs - beta * (ST - expected_ST)

    # Actualiser et calculer le prix
    price = np.exp(-params.r * params.T) * np.mean(adjusted_payoffs)

    return price

'''
params = OptionParameters(S0=342.3699951171875,K=342.3699951171875,r=0.04,sigma=0.28821203685561697,T=1)
price = control_variate_pricing(params, 100000)
print("Prix Monte Carlo avec control variable :", price)
'''