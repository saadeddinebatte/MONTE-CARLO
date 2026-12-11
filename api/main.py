from fastapi import FastAPI
from fastapi import HTTPException
from pydantic import BaseModel
from fastapi.responses import HTMLResponse
import pandas as pd
from core.parameters import OptionParameters
from preprocessing.market_data import prepare_market_data
from simulation.classic import monte_carlo_pricing
from simulation.classic import plot_simulations
from simulation.antithetic import antithetic_pricing
from simulation.control_variate import control_variate_pricing
from simulation.sobol import sobol_pricing
from core.black_scholes import black_scholes_price
from evaluation.convergence import plot_convergence_comparison
from evaluation.comparison import compare_methods
from evaluation.comparison import calculate_metrics
from typing import Literal
from greeks.estimation import *
from data_collection.yahoo_finance import (
    download_market_data,
    get_available_expirations,
    get_option_chain
)

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))


app = FastAPI(title="Monte Carlo Pricing Engine")


# Paramètres envoyés par l'utilisateur
class PredictionRequest(BaseModel):
    K: float
    r: float
    T: float
    n_simulations: int = 10000
    option_type: Literal["call", "put"]
    method: Literal["classic", "antithetic", "control", "sobol", "black_scholes"] = "classic"
    seed: int = 42


# Récupération automatique des données de marché
# Avant : data = pd.read_csv("data/raw/AAPL.csv")
data = download_market_data("AAPL", period="2y", interval="1d")
market_data = prepare_market_data(data)

S0 = market_data["S0"]
sigma = market_data["sigma"]


@app.get("/")
def home():
    return {"message": "Monte Carlo Pricing API"}



@app.get("/market-data")
def get_market_data():
    return {
        "S0": float(S0),
        "sigma": float(sigma)
    }


#http://127.0.0.1:8000/price price indique l'adresse de la route http
@app.post("/price/mc")
def price_option_mc(request: PredictionRequest):

    params = OptionParameters(
        S0=S0,
        K=request.K,
        r=request.r,
        sigma=sigma,
        T=request.T
    )

    # Générer Z
    rng = np.random.default_rng(request.seed)
    Z = rng.standard_normal(request.n_simulations)

    price = monte_carlo_pricing(params,request.n_simulations,request.option_type,Z,request.seed)

    return {
        "estimated_price": float(price)
    }



@app.post("/price/antithetic")
def price_option_antithetic(request: PredictionRequest):

    params = OptionParameters(
        S0=S0,
        K=request.K,
        r=request.r,
        sigma=sigma,
        T=request.T
    )

    rng = np.random.default_rng(request.seed)
    Z = rng.standard_normal(request.n_simulations)

    price = antithetic_pricing(
        params,
        request.n_simulations,
        request.option_type,
        Z,
        request.seed
    )

    return {
        "estimated_price": float(price)
    }

@app.post("/price/control")
def price_option_control(request: PredictionRequest):

    params = OptionParameters(
        S0=S0,
        K=request.K,
        r=request.r,
        sigma=sigma,
        T=request.T
    )

    rng = np.random.default_rng(request.seed)
    Z = rng.standard_normal(request.n_simulations)

    price = control_variate_pricing(
        params,
        request.n_simulations,
        request.option_type,
        Z,
        request.seed
    )

    return {
        "estimated_price": float(price)
    }

@app.post("/price/sobol")
def price_option_sobol(request: PredictionRequest):

    params = OptionParameters(
        S0=S0,
        K=request.K,
        r=request.r,
        sigma=sigma,
        T=request.T
    )

    price = sobol_pricing(
        params,
        request.n_simulations,
        request.option_type,
        seed=request.seed
    )

    return {
        "estimated_price": float(price)
    }

@app.post("/price/black_scholes")
def price_black_scholes(request: PredictionRequest):

    # Création de l'objet avec les paramètres
    params = OptionParameters(
        S0=S0,
        K=request.K,
        r=request.r,
        sigma=sigma,
        T=request.T
    )

    prix=black_scholes_price(params.S0, params.K, params.r, params.sigma, params.T,request.option_type)
    return {
            "estimated_price": prix
        }

'''
@app.post("/compare")
def compare_methods(request: PredictionRequest):

    params = OptionParameters(
        S0=S0,
        K=request.K,
        r=request.r,
        sigma=sigma,
        T=request.T
    )

    N = request.n_simulations

    # Génération commune
    rng = np.random.default_rng(42)
    Z = rng.standard_normal(N)

    # Les trois méthodes utilisent le même Z
    price_mc = monte_carlo_pricing(
        params, N, request.option_type, Z=Z
    )

    price_av = antithetic_pricing(
        params, N, request.option_type, Z=Z
    )

    price_cv = control_variate_pricing(
        params, N, request.option_type, Z=Z
    )

    return {
        "price_mc": float(price_mc),
        "price_av": float(price_av),
        "price_cv": float(price_cv)
    }'''








@app.post("/simulate", response_class=HTMLResponse)
def simulate_option(request: PredictionRequest):

    params = OptionParameters(
        S0=S0,
        K=request.K,
        r=request.r,
        sigma=sigma,
        T=request.T
    )

    fig = plot_simulations(
        params,
        request.n_simulations,
        n_steps=100
    )

    return fig.to_html(full_html=True, include_plotlyjs="cdn")


@app.post("/convergence", response_class=HTMLResponse)
def convergence(request: PredictionRequest):

    params = OptionParameters(
        S0=S0,
        K=request.K,
        r=request.r,
        sigma=sigma,
        T=request.T
    )

    sample_sizes = [256, 512, 1024, 2048, 4096, 8192, 16384] #Cela permet d'utiliser des puissances de 2

    fig = plot_convergence_comparison(params, sample_sizes,request.option_type)

    return fig.to_html(full_html=True, include_plotlyjs="cdn")


@app.post("/compare")
def compare_pricing_methods(request: PredictionRequest):

    # Création de l'objet OptionParameters
    params = OptionParameters(
        S0=S0,
        K=request.K,
        r=request.r,
        sigma=sigma,
        T=request.T
    )

    # Comparaison des méthodes
    results = compare_methods(
        params,
        request.n_simulations,
        request.option_type
    )

    return results





@app.post("/metrics")
def pricing_metrics(request: PredictionRequest):

    # Création de l'objet OptionParameters
    params = OptionParameters(
        S0=S0,
        K=request.K,
        r=request.r,
        sigma=sigma,
        T=request.T
    )

    # Prix théorique Black-Scholes
    reference_price = black_scholes_price(
        params.S0,
        params.K,
        params.r,
        params.sigma,
        params.T,
        request.option_type
    )

    # Calcul des métriques
    metrics_mc = calculate_metrics(
        monte_carlo_pricing,
        params,
        request.n_simulations,
        request.option_type,
        reference_price,
        seed=request.seed
    )

    metrics_av = calculate_metrics(
        antithetic_pricing,
        params,
        request.n_simulations,
        request.option_type,
        reference_price,
        seed=request.seed
    )

    metrics_cv = calculate_metrics(
        control_variate_pricing,
        params,
        request.n_simulations,
        request.option_type,
        reference_price,
        seed=request.seed
    )

    metrics_sobol = calculate_metrics(
        sobol_pricing,
        params,
        request.n_simulations,
        request.option_type,
        reference_price,
        seed=request.seed
    )

    return {
        "Monte_Carlo": metrics_mc,
        "Antithetic_Variates": metrics_av,
        "Control_Variate": metrics_cv,
        "Quasi_Monte_Carlo_Sobol": metrics_sobol
    }










PRICING_METHODS = {
    "classic": monte_carlo_pricing,
    "antithetic": antithetic_pricing,
    "control": control_variate_pricing,
    "sobol": sobol_pricing,
    "black_scholes": black_scholes_pricing
}

@app.post("/greeks/delta")
def get_delta(request: PredictionRequest):

    params = OptionParameters(
        S0=S0,
        K=request.K,
        r=request.r,
        sigma=sigma,
        T=request.T
    )



    delta = estimate_delta(
        pricing_function=PRICING_METHODS[request.method],
        params=params,
        n_simulations=request.n_simulations,
        option_type=request.option_type,
        h=params.S0 * 0.001,
        seed=request.seed
    )

    return {
        "Delta": float(delta),
        "option_type": request.option_type
    }


@app.post("/greeks/delta-curve", response_class=HTMLResponse)
def get_delta_curve(request: PredictionRequest):

    params = OptionParameters(
        S0=S0,
        K=request.K,
        r=request.r,
        sigma=sigma,
        T=request.T
    )


    pricing_function = PRICING_METHODS[request.method]

    fig = plot_delta_curve(
        pricing_function=pricing_function,
        params=params,
        n_simulations=request.n_simulations,
        option_type=request.option_type,
        h=params.S0 * 0.001,
        seed=request.seed
    )

    return fig.to_html(
        full_html=True,
        include_plotlyjs="cdn"
    )


# ==============================
# GAMMA
# ==============================

@app.post("/greeks/gamma")
def get_gamma(request: PredictionRequest):

    params = OptionParameters(S0, request.K, request.r, sigma, request.T)

    gamma = estimate_gamma(
        PRICING_METHODS[request.method],
        params,
        request.n_simulations,
        request.option_type,
        params.S0 * 0.01,
        seed=request.seed
    )

    return {"Gamma": float(gamma)}


@app.post("/greeks/gamma-curve", response_class=HTMLResponse)
def get_gamma_curve(request: PredictionRequest):

    params = OptionParameters(S0, request.K, request.r, sigma, request.T)

    fig = plot_gamma_curve(
        PRICING_METHODS[request.method],
        params,
        request.n_simulations,
        request.option_type,
        params.S0 * 0.01,
        seed=request.seed
    )

    return fig.to_html(full_html=True, include_plotlyjs="cdn")


# ==============================
# VEGA
# ==============================

@app.post("/greeks/vega")
def get_vega(request: PredictionRequest):

    params = OptionParameters(S0, request.K, request.r, sigma, request.T)

    vega = estimate_vega(
        PRICING_METHODS[request.method],
        params,
        request.n_simulations,
        request.option_type,
        h=0.001,
        seed=request.seed
    )

    return {"Vega": float(vega)}


@app.post("/greeks/vega-curve", response_class=HTMLResponse)
def get_vega_curve(request: PredictionRequest):

    params = OptionParameters(S0, request.K, request.r, sigma, request.T)

    fig = plot_vega_curve(
        PRICING_METHODS[request.method],
        params,
        request.n_simulations,
        request.option_type,
        h=0.001,
        seed=request.seed
    )

    return fig.to_html(full_html=True, include_plotlyjs="cdn")


# ==============================
# THETA
# ==============================

@app.post("/greeks/theta")
def get_theta(request: PredictionRequest):

    params = OptionParameters(S0, request.K, request.r, sigma, request.T)

    theta = estimate_theta(
        PRICING_METHODS[request.method],
        params,
        request.n_simulations,
        request.option_type,
        h=1/365,
        seed=request.seed      #si on a pas fait seed= il va croire que c'est Z ,car c'est l'ordre
    )

    return {"Theta": float(theta)}


@app.post("/greeks/theta-curve", response_class=HTMLResponse)
def get_theta_curve(request: PredictionRequest):

    params = OptionParameters(S0, request.K, request.r, sigma, request.T)

    fig = plot_theta_curve(
        PRICING_METHODS[request.method],
        params,
        request.n_simulations,
        request.option_type,
        1/365,
        request.seed
    )

    return fig.to_html(full_html=True, include_plotlyjs="cdn")


# ==============================
# RHO
# ==============================

@app.post("/greeks/rho")
def get_rho(request: PredictionRequest):

    params = OptionParameters(S0, request.K, request.r, sigma, request.T)

    rho = estimate_rho(
        PRICING_METHODS[request.method],
        params,
        request.n_simulations,
        request.option_type,
        h=0.0001,
        seed=request.seed
    )

    return {"Rho": float(rho)}


@app.post("/greeks/rho-curve", response_class=HTMLResponse)
def get_rho_curve(request: PredictionRequest):

    params = OptionParameters(S0, request.K, request.r, sigma, request.T)

    fig = plot_rho_curve(
        PRICING_METHODS[request.method],
        params,
        request.n_simulations,
        request.option_type,
        0.0001,
        request.seed
    )

    return fig.to_html(full_html=True, include_plotlyjs="cdn")




@app.get("/options/expirations")
def available_expirations(ticker: str = "AAPL"):
    try:
        expirations = get_available_expirations(ticker)
        return {"expirations": expirations}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/options/chain")
def option_chain(
    ticker: str = "AAPL",
    expiration: str = ""
):
    try:
        calls, puts = get_option_chain(ticker, expiration)

        return {
            "calls": calls.to_dict(orient="records"),
            "puts": puts.to_dict(orient="records")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
