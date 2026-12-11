import numpy as np
import time
from simulation.classic import monte_carlo_pricing
from simulation.antithetic import antithetic_pricing
from simulation.control_variate import control_variate_pricing
from simulation.sobol import sobol_pricing


def compare_methods(params, n_simulations, option_type):
    """
    Comparer Classic, Antithetic et Control Variate
    en utilisant les Common Random Numbers.
    """

    n_repetitions = 100

    rng = np.random.default_rng(42)

    prices_mc = []
    prices_av = []
    prices_cv = []
    prices_sobol = []

    for i in range(n_repetitions):

        # Générer un nouveau Z pour chaque répétition
        Z = rng.standard_normal(n_simulations)

        # Utiliser le même Z pour les trois méthodes
        prices_mc.append(
            monte_carlo_pricing(
                params, n_simulations, option_type,Z, seed=42
            ) 
        )

        prices_av.append(
            antithetic_pricing(
                params, n_simulations, option_type, Z,seed=42
            )
        )

        prices_cv.append(
            control_variate_pricing(
                params, n_simulations, option_type,Z, seed=42
            )
        )

        prices_sobol.append(
            sobol_pricing(
                params, n_simulations, option_type, seed=42 + i
            )
        )

    # Calcul des variances
    variance_mc = np.var(prices_mc, ddof=1)
    variance_av = np.var(prices_av, ddof=1)
    variance_cv = np.var(prices_cv, ddof=1)
    variance_sobol = np.var(prices_sobol, ddof=1)

    # Réduction de variance
    variance_reduction1 = (1 - variance_av / variance_mc) * 100
    variance_reduction2 = (1 - variance_cv / variance_mc) * 100
    variance_reduction3 = (1 - variance_sobol / variance_mc) * 100

    return {
        "variance_mc": variance_mc,
        "variance_av": variance_av,
        "variance_cv": variance_cv,
        "variance_sobol": variance_sobol,
        "variance_reduction avec variable antithetic": variance_reduction1,
        "variance_reduction avec variable de control": variance_reduction2,
        "variance_reduction avec Sobol": variance_reduction3
    }

def calculate_metrics(
    pricing_method,
    params,
    n_simulations,
    option_type,
    reference_price,
    seed=42
):
    """
    Calculer l'erreur absolue, l'erreur relative
    et le temps d'exécution.
    """

    # Générer Z
    rng = np.random.default_rng(seed)
    Z = rng.standard_normal(n_simulations)

    # Mesurer le temps d'exécution
    start = time.perf_counter()

    if pricing_method == sobol_pricing:

        estimated_price = pricing_method(
            params,
            n_simulations,
            option_type,
            seed=seed
        )

    else:

        estimated_price = pricing_method(
            params,
            n_simulations,
            option_type,
            Z=Z,
            seed=seed
        )

    end = time.perf_counter()

    execution_time = end - start

    # Calcul des erreurs
    absolute_error = abs(estimated_price - reference_price)

    relative_error = (
        absolute_error / abs(reference_price)
    ) * 100

    return {
        "estimated_price": estimated_price,
        "absolute_error": absolute_error,
        "relative_error": relative_error,
        "execution_time": execution_time
    }
'''
params = OptionParameters(S0=342.3699951171875,K=342.3699951171875,r=0.04,sigma=0.28821203685561697,T=1)
result=compare_methods(params, 1000)
print(result)
'''