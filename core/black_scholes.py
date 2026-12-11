import numpy as np
from scipy.stats import norm



def black_scholes_price(S0, K, r, sigma, T, option_type):

    d1 = (np.log(S0 / K) + (r + sigma**2 / 2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)

    if option_type == "call":
        price = S0 * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)

    elif option_type == "put":
        price = K * np.exp(-r * T) * norm.cdf(-d2) - S0 * norm.cdf(-d1)

    else:
        raise ValueError("option_type doit être 'call' ou 'put'")

    return price


def black_scholes_greek(greek, params, option_type):
    """Greeks analytiques de Black-Scholes (mêmes unités que les différences finies)."""

    S0, K, r, sigma, T = params.S0, params.K, params.r, params.sigma, params.T

    d1 = (np.log(S0 / K) + (r + sigma**2 / 2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)

    if greek == "delta":
        return norm.cdf(d1) if option_type == "call" else norm.cdf(d1) - 1

    if greek == "gamma":
        return norm.pdf(d1) / (S0 * sigma * np.sqrt(T))

    if greek == "vega":
        return S0 * norm.pdf(d1) * np.sqrt(T)

    if greek == "theta":   # convention du projet : dV/dt (par an)
        first = -S0 * norm.pdf(d1) * sigma / (2 * np.sqrt(T))
        if option_type == "call":
            return first - r * K * np.exp(-r * T) * norm.cdf(d2)
        return first + r * K * np.exp(-r * T) * norm.cdf(-d2)

    if greek == "rho":
        if option_type == "call":
            return K * T * np.exp(-r * T) * norm.cdf(d2)
        return -K * T * np.exp(-r * T) * norm.cdf(-d2)

    raise ValueError("Greek inconnu")

def black_scholes_pricing(params, n_simulations, option_type, Z=None, seed=42):  #black_scholes_pricing est un adaptateur : il donne à Black-Scholes la même signature que tes méthodes Monte Carlo. Il ne fait aucun calcul nouveau.
    """Wrapper : même signature que les méthodes Monte Carlo."""
    return black_scholes_price(
        params.S0, params.K, params.r, params.sigma, params.T, option_type
    )




#def calculate_greeks(S0, K, r, sigma, T, option_type):
    #"""
    #Calculer Delta, Gamma, Vega, Theta et Rho.
    #"""
    #pass

