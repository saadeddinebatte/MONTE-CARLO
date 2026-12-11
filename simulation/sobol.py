
import numpy as np
from scipy.stats import qmc, norm
from core.pricing import calculate_payoff


def sobol_pricing(params, n_simulations, option_type, seed=42):
    """
    Utiliser la séquence de Sobol pour améliorer
    la couverture de l'espace des simulations.
    """

    # Générer les nombres quasi-aléatoires de Sobol
    sampler = qmc.Sobol(d=1, scramble=True, seed=seed)

    # Générer les points de Sobol
    U = sampler.random(n=n_simulations).flatten()

    # Éviter les valeurs 0 et 1
    U = np.clip(U, 1e-10, 1 - 1e-10)

    # Transformer en variables normales standards
    Z = norm.ppf(U)

    # Simuler les prix à maturité
    ST = params.S0 * np.exp(
        (params.r - params.sigma**2 / 2) * params.T
        + params.sigma * np.sqrt(params.T) * Z
    )

    # Calculer les payoffs
    payoffs = calculate_payoff(ST, params.K, option_type)

    # Actualiser et calculer le prix
    price = np.exp(-params.r * params.T) * np.mean(payoffs)

    return price
