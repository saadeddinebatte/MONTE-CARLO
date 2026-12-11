#Est-ce que mon algorithme Monte Carlo converge vers le prix théorique ?
#Combien de simulations sont nécessaires pour obtenir une bonne précision ?
#Quelle méthode converge le plus rapidement ?

import matplotlib.pyplot as plt
from simulation.classic import monte_carlo_pricing
from simulation.antithetic import antithetic_pricing
from simulation.control_variate import control_variate_pricing
from simulation.sobol import sobol_pricing
from core.black_scholes import black_scholes_price
import plotly.graph_objects as go
import numpy as np


def convergence_analysis(params, simulation_function,
                         sample_sizes, option_type, Z=None):

    results = []

    for n in sample_sizes:

        if simulation_function == sobol_pricing:

            price = simulation_function(
                params, n, option_type, seed=42
            )

        else:
            # Prendre les n premières valeurs de Z
            Z_n = Z[:n]

            price = simulation_function(
                params, n, option_type, Z=Z_n
            )

        results.append({
            "n_simulations": n,
            "price": price
        })

    return results



'''
def plot_convergence_comparison(params, sample_sizes):
    """Comparer la convergence des trois méthodes Monte Carlo."""

    # Étudier la convergence
    results1 = convergence_analysis(params, monte_carlo_pricing, sample_sizes)
    results2 = convergence_analysis(params, antithetic_pricing, sample_sizes)
    results3 = convergence_analysis(params, control_variate_pricing, sample_sizes)

    # Prix théorique Black-Scholes
    reference_price = black_scholes_call(
        params.S0, params.K, params.r, params.sigma, params.T
    )

    # Tracer les courbes
    plt.figure(figsize=(10, 6))

    plt.plot(sample_sizes, [r["price"] for r in results1],
             marker='o', label="Monte Carlo classique", color='green')

    plt.plot(sample_sizes, [r["price"] for r in results2],
             marker='s', label="Antithetic Variates", color='blue')

    plt.plot(sample_sizes, [r["price"] for r in results3],
             marker='^', label="Control Variate", color='pink')

    plt.axhline(y=reference_price, color='red',
                linestyle='--', label="Black-Scholes")

    plt.xscale("log")
    plt.title("Convergence Comparison")
    plt.xlabel("Number of Simulations")
    plt.ylabel("Option Price")
    plt.legend()
    plt.grid(True)
    plt.show()'''



def plot_convergence_comparison(params, sample_sizes, option_type):

    # Nombre maximal de simulations
    max_simulations = max(sample_sizes)

    # Générer Z une seule fois
    rng = np.random.default_rng(42)

    Z = rng.standard_normal(max_simulations)

    # Comparaison avec le même Z
    results1 = convergence_analysis(
        params, monte_carlo_pricing,
        sample_sizes, option_type, Z
    )

    results2 = convergence_analysis(
        params, antithetic_pricing,
        sample_sizes, option_type, Z
    )

    results3 = convergence_analysis(
        params, control_variate_pricing,
        sample_sizes, option_type, Z
    )

    results4 = convergence_analysis(
    params, sobol_pricing,
    sample_sizes, option_type
    )

    reference_price = black_scholes_price(
        params.S0, params.K, params.r,
        params.sigma, params.T, option_type
    )

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=sample_sizes,
        y=[r["price"] for r in results1],
        mode="lines+markers",
        name="Monte Carlo classique"
    ))

    fig.add_trace(go.Scatter(
        x=sample_sizes,
        y=[r["price"] for r in results2],
        mode="lines+markers",
        name="Antithetic Variates"
    ))

    fig.add_trace(go.Scatter(
        x=sample_sizes,
        y=[r["price"] for r in results3],
        mode="lines+markers",
        name="Control Variate"
    ))

    fig.add_trace(go.Scatter(
    x=sample_sizes,
    y=[r["price"] for r in results4],
    mode="lines+markers",
    name="Quasi-Monte Carlo (Sobol)"
    ))

    fig.add_hline(
        y=reference_price,
        line_dash="dash",
        line_color="red",
        annotation_text="Black-Scholes"
    )

    fig.update_layout(
        title="Convergence Comparison",
        xaxis_title="Number of Simulations",
        yaxis_title="Option Price",
        xaxis_type="log",
        template="plotly_white"
    )

    return fig