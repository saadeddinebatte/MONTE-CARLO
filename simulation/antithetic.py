import numpy as np
from core.pricing import calculate_payoff



def simulate_terminal_prices(params, n_simulations,Z=None,seed=42):

    if Z is None:
        rng = np.random.default_rng(seed)
        Z = rng.standard_normal(n_simulations)

    Z1 = Z
    Z2 = -Z1

    ST1 = params.S0 * np.exp(
        (params.r - params.sigma**2 / 2) * params.T
        + params.sigma * np.sqrt(params.T) * Z1
    )

    ST2 = params.S0 * np.exp(
        (params.r - params.sigma**2 / 2) * params.T
        + params.sigma * np.sqrt(params.T) * Z2
    )

    return ST1, ST2


def antithetic_pricing(params, n_simulations, option_type, Z=None,seed=42):

    ST1, ST2 = simulate_terminal_prices(
        params,
        n_simulations,
        Z,
        seed
    )

    payoff1 = calculate_payoff(ST1, params.K, option_type)
    payoff2 = calculate_payoff(ST2, params.K, option_type)

    average_payoffs = (payoff1 + payoff2) / 2

    price = np.exp(-params.r * params.T) * np.mean(average_payoffs)

    return price

'''
price = antithetic_pricing(params, 100000)
print("Prix Monte Carlo avec antithetic variable :", price)
'''