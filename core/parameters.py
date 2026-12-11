import pandas as pd
from preprocessing.market_data import prepare_market_data




# 3. Définir les paramètres de l'option
class OptionParameters:

    def __init__(self, S0, K, r, sigma, T):
        self.S0 = S0
        self.K = K
        self.r = r
        self.sigma = sigma
        self.T = T



        