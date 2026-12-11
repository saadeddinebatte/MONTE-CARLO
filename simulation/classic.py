import numpy as np
from core.pricing import calculate_payoff
import plotly.graph_objects as go



def simulate_terminal_prices(params, n_simulations, Z=None, seed=42):
    """Simuler les prix à maturité avec le modèle GBM."""

    if Z is None:
        rng = np.random.default_rng(seed)
        Z = rng.standard_normal(n_simulations)

    # Modèle GBM :plusieurs ST car on a plusieurs Z
    ST = params.S0 * np.exp(
        (params.r - (params.sigma**2)/2) * params.T
        + params.sigma * np.sqrt(params.T) * Z
    )

    return ST #vecteur ST

def monte_carlo_pricing(params, n_simulations, option_type, Z=None, seed=42):
    """Estimer le prix de l'option par Monte Carlo classique."""

    # Simuler les prix à maturité
    ST = simulate_terminal_prices(
        params,
        n_simulations,
        Z=Z,
        seed=seed
    )

    # Calculer les payoffs
    payoffs = calculate_payoff(ST, params.K, option_type)

    # Actualiser et calculer la moyenne
    price = np.exp(-params.r * params.T) * np.mean(payoffs)

    return price




#c'est juste pour visualiser les chemin possible de ST entre 0 et T 
#S(t + dt) = S(t) \cdot \exp\left( \left( \mu - \frac{1}{2}\sigma^2 \right)dt + \sigma \sqrt{dt} \, Z \right)$$
def simulate_paths(params, n_simulations, n_steps):
    """
    Simule toutes les trajectoires du Mouvement Brownien Géométrique (GBM) 
    depuis t=0 jusqu'à t=T.
    """
    dt = params.T / n_steps
    t = np.linspace(0, params.T, n_steps + 1)
    
    # 1. Génération d'une matrice de variables normales standard (simulations x pas_de_temps)
    Z = np.random.standard_normal((n_simulations, n_steps))
    
    # 2. Matrice pour stocker les prix (lignes = simulations, colonnes = temps)
    S = np.zeros((n_simulations, n_steps + 1))
    S[:, 0] = params.S0  # Prix initial à t = 0 pour toutes les simulations
    
    # 3. Calcul itératif de chaque pas de temps
    drift = (params.r - 0.5 * params.sigma**2) * dt
    diffusion_coeff = params.sigma * np.sqrt(dt)
    
    for i in range(n_steps):
        # Formule de récurrence du GBM pour chaque trajectoire en même temps
        S[:, i + 1] = S[:, i] * np.exp(drift + diffusion_coeff * Z[:, i])
        
    return t, S  # t = l'axe du temps, S = la matrice des prix (toutes les courbes)





def plot_simulations(params, n_simulations, n_steps):

    t, S_paths = simulate_paths(params, n_simulations, n_steps)

    fig = go.Figure()

    for i in range(n_simulations):
        fig.add_trace(go.Scatter(
            x=t,
            y=S_paths[i],
            mode="lines",
            opacity=0.5,
            showlegend=False
        ))

    fig.update_layout(
        title="Geometric Brownian Motion Simulations",
        xaxis_title="Time (Years)",
        yaxis_title="Stock Price ($)",
        template="plotly_white"
    )

    return fig


'''
price = monte_carlo_pricing(params, 100000)
print("Prix Monte Carlo classic :", price)

#courbe se S(t+dt)
n_simulations = 100000  # Nombre de courbes à afficher
n_steps = 252        # Nombre de pas de temps (ex: 252 jours de bourse)
plot_simulations(params, n_simulations, n_steps)


start = time.perf_counter()
price = monte_carlo_pricing(params, n_simulations)
end = time.perf_counter()
execution_time = end - start
print("Execution time :", execution_time, "seconds")'''