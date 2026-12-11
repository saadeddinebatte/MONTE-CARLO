import numpy as np
import pandas as pd

#tous les rt
def calculate_returns(prices):
    """Calculer les rendements logarithmiques."""
    returns = np.log(prices / prices.shift(1))
    return returns.dropna()

# sigma
def calculate_volatility(returns, periods=252):
    """Calculer la volatilité historique annualisée."""

    daily_volatility = returns.std()

    annual_volatility = daily_volatility * np.sqrt(periods)

    return annual_volatility



# S0
def get_initial_price(data):
    """Extraire le dernier prix disponible."""

    initial_price = data["Close"].iloc[-1]

    return initial_price

def prepare_market_data(data):
    """Préparer les données pour le moteur financier."""

    # Extraire les prix de clôture
    prices = data["Close"].dropna()

    # Calculer les rendements logarithmiques
    returns = calculate_returns(prices)

    # Calculer la volatilité annualisée
    volatility = calculate_volatility(returns)

    # Extraire le dernier prix
    initial_price = get_initial_price(data)

    return {
        "S0": initial_price,
        "sigma": volatility,
        "returns": returns
    }


'''
# Charger les données historiques
data = pd.read_csv("data/raw/AAPL.csv")

# Préparer les données
results = prepare_market_data(data)

# Afficher les résultats
print("Prix initial S0 :", results["S0"])

print("Volatilité annualisée :",results["sigma"])

print("Rendements logarithmiques :")
print(results["returns"].head())'''