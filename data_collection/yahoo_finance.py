
# Il contient les fonctions permettant de télécharger les données.

import yfinance as yf
import os
import pandas as pd
from datetime import date


# 1. Télécharger les données historiques
def download_market_data(ticker, period="2y", interval="1d"):
    """
    Télécharger les données historiques depuis Yahoo Finance.
    """

    stock = yf.Ticker(ticker)

    data = stock.history(
        period=period,
        interval=interval
    )

    if data.empty:
        raise ValueError(f"Aucune donnée trouvée pour {ticker}")

    return data


# 2. Enregistrer les données historiques
def save_market_data(data, ticker):
    """
    Enregistrer les données historiques dans data/raw/.
    """

    folder = "data/raw"
    os.makedirs(folder, exist_ok=True)

    file_path = os.path.join(folder, f"{ticker}.csv")

    data.to_csv(file_path)

    print(f"Données enregistrées dans : {file_path}")


# 3. Récupérer les échéances disponibles
def get_available_expirations(ticker):
    """
    Récupérer les échéances futures disponibles
    pour un actif donné.
    """

    stock = yf.Ticker(ticker)

    expirations = stock.options

    today = date.today()

    # Conserver uniquement les échéances futures
    future_expirations = [
        expiration
        for expiration in expirations
        if date.fromisoformat(expiration) > today
    ]

    if not future_expirations:
        raise ValueError(
            f"Aucune échéance future disponible pour {ticker}"
        )

    return future_expirations


# 4. Récupérer la chaîne d'options d'une échéance
def get_option_chain(ticker, expiration):
    """
    Récupérer les chaînes d'options Call et Put
    pour une échéance donnée.
    """

    stock = yf.Ticker(ticker)

    expirations = stock.options

    if expiration not in expirations:
        raise ValueError(
            f"Expiration indisponible. Dates disponibles : {expirations}"
        )

    option_chain = stock.option_chain(expiration)

    calls = option_chain.calls.copy()
    puts = option_chain.puts.copy()

    # Supprimer les contrats contenant au moins une valeur manquante
    calls = calls.dropna()
    puts = puts.dropna()

    return calls, puts

# 5. Récupérer toutes les chaînes d'options disponibles
def get_all_option_chains(ticker):
    """
    Récupérer les contrats Call et Put
    pour toutes les échéances futures disponibles.
    """

    expirations = get_available_expirations(ticker)

    all_options = []

    for expiration in expirations:

        calls, puts = get_option_chain(ticker, expiration)

        # Ajouter les informations sur l'échéance et le type
        calls = calls.copy()
        puts = puts.copy()

        calls["expiration"] = expiration
        calls["option_type"] = "Call"

        puts["expiration"] = expiration
        puts["option_type"] = "Put"

        all_options.append(calls)
        all_options.append(puts)

    if not all_options:
        raise ValueError(f"Aucun contrat disponible pour {ticker}")

    return pd.concat(all_options, ignore_index=True)


# Exécution directe du fichier : tests et téléchargement
if __name__ == "__main__":

    ticker = "AAPL"

    # Télécharger les données historiques
    data = download_market_data(ticker)

    save_market_data(data, ticker)

    # Récupérer les échéances disponibles
    expirations = get_available_expirations(ticker)

    print("Échéances disponibles :")
    print(expirations)

    # Récupérer toutes les chaînes d'options
    all_options = get_all_option_chains(ticker)

    print("\nToutes les options :")
    print(all_options.head())

    print("\nÉchéances récupérées :")
    print(all_options["expiration"].unique())

