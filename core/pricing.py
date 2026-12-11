import numpy as np

def call_payoff(ST, K):
    return np.maximum(ST - K, 0)

def put_payoff(ST, K):
    return np.maximum(K - ST, 0)

def calculate_payoff(ST, K, option_type):
    if option_type == "call":
        return call_payoff(ST, K)
    elif option_type == "put":
        return put_payoff(ST, K)
    else:
        raise ValueError("Type d'option invalide")

#on va l'utiliser dans monte carlo C0 = e−rT EQ [max(ST − K, 0)]