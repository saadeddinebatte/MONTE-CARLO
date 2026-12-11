
import streamlit as st
import requests
import pandas as pd
import base64
import streamlit.components.v1 as components
from datetime import date
#from video import set_video_background

# Configuration
API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Monte Carlo Pricing Engine",
    page_icon="📈",
    layout="wide"
)

#video
# Background video
def set_video_background(video_path):

    with open(video_path, "rb") as video_file:
        video_base64 = base64.b64encode(
            video_file.read()
        ).decode()

    video_html = f"""
    <style>

    /* Video background */
    #background-video {{
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        object-fit: cover;
        z-index: -2;
    }}

    /* Dark overlay */
    .stApp {{
        background: transparent;
    }}

    .stApp::before {{
        content: "";
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(5, 12, 25, 0.75);
        z-index: -1;
    }}

    </style>

    <video autoplay muted loop playsinline id="background-video">
        <source src="data:video/mp4;base64,{video_base64}"
                type="video/mp4">
    </video>
    """

    st.markdown(video_html, unsafe_allow_html=True)

set_video_background("ui/background.mp4")



# Titre
st.title("📈 Monte Carlo Pricing Engine")
st.caption("European Options Pricing & Quantitative Analysis")

st.divider()

# -----------------------------
# 1. Sidebar : paramètres
# -----------------------------

st.sidebar.header("⚙️ Market Comparison")

ticker = "AAPL"

option_type = st.sidebar.selectbox(
    "Option Type",
    options=["call", "put"],
    format_func=lambda x: x.capitalize()
)

r = st.sidebar.number_input(
    "Risk-free Rate (r)",
    min_value=-0.10,
    max_value=1.0,
    value=0.04,
    step=0.01,
    format="%.4f"
)


# Récupération des échéances disponibles depuis l'API
response = requests.get(
    f"{API_URL}/options/expirations",
    params={"ticker": ticker}
)
response.raise_for_status()

expirations = response.json()["expirations"]

selected_expiration = st.sidebar.selectbox(
    "Select Expiration Date",
    expirations
)

# Calcul automatique de la maturité
expiration_date = date.fromisoformat(selected_expiration)
days_remaining = (expiration_date - date.today()).days
T = days_remaining / 365

st.sidebar.metric("Time to Maturity (T)", f"{T:.4f} years")


# Récupération de la chaîne d'options depuis l'API
response = requests.get(
    f"{API_URL}/options/chain",
    params={
        "ticker": ticker,
        "expiration": selected_expiration
    }
)
if response.status_code != 200:
    st.error("Erreur retournée par FastAPI")
    st.code(response.text)
    st.stop()

data = response.json()

calls = pd.DataFrame(data["calls"])
puts = pd.DataFrame(data["puts"])

contracts = calls if option_type == "call" else puts

strikes = sorted(contracts["strike"].unique())

K = st.sidebar.selectbox("Strike Price (K)", strikes)

contract = contracts[contracts["strike"] == K].iloc[0]

market_price = float(contract["lastPrice"])
implied_volatility = float(contract["impliedVolatility"])

st.sidebar.metric("Market Price", f"${market_price:.2f}")
st.sidebar.metric(
    "Implied Volatility",
    f"{implied_volatility * 100:.2f}%"
)


n_simulations = st.sidebar.number_input(
    "Number of Simulations",
    min_value=100,
    max_value=1000000,
    value=10000,
    step=1000
)

payload = {
    "K": float(K),
    "r": float(r),
    "T": float(T),
    "n_simulations": int(n_simulations),
    "option_type": option_type,
    "seed": 42
}

# -----------------------------
# 2. Fonction de communication API
# -----------------------------

def call_put_api(endpoint, payload):
    try:
        response = requests.post(
            f"{API_URL}{endpoint}",
            json=payload,
            timeout=120
        )
        response.raise_for_status()
        return response

    except requests.exceptions.RequestException as e:
        st.error(f"API Error: {e}")
        return None


# -----------------------------
# 3. Informations de marché
# -----------------------------

st.header("Market Information")

col1, col2, col3 = st.columns(3)

# Ces valeurs doivent correspondre aux données
# calculées par ton API.
with col1:
    st.metric("Underlying Asset", "AAPL")      ###############################################

response = requests.get(f"{API_URL}/market-data")

if response.status_code == 200:
    market_data = response.json()

    S0 = market_data["S0"]
    sigma = market_data["sigma"]

    with col2:
        st.metric("Initial Price (S0)", f"{S0:.2f} $")

    with col3:
        st.metric("Historical Volatility", f"{sigma * 100:.2f} %")

st.divider()

# -----------------------------
# 4. Onglets principaux
# -----------------------------

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "💰 Pricing",
    "📊 Simulations",
    "📉 Convergence",
    "⚖️ Comparison",
    "⏱️ Performance Metrics",
    "📈 Greeks "
])


# =============================
# TAB 1 : PRICING
# =============================

with tab1:

    st.header("Option Pricing")

    methods = {
        "Monte Carlo Classic": "/price/mc",
        "Antithetic Variates": "/price/antithetic",
        "Control Variate": "/price/control",
        "Quasi-Monte Carlo (Sobol)": "/price/sobol",
        "Black-Scholes": "/price/black_scholes"

    }

    selected_method = st.selectbox(
        "Select Pricing Method",
        list(methods.keys())
    )

    if st.button("Calculate Option Price", type="primary"):

        response = call_put_api(
            methods[selected_method],
            payload
        )

        if response:
            result = response.json()

            st.success("Pricing completed successfully!")

            st.metric(
                "Estimated Option Price",
                f"${result['estimated_price']:.6f}"
            )


# =============================
# TAB 2 : SIMULATIONS
# =============================

with tab2:

    st.header("Geometric Brownian Motion")

    n_paths = st.slider(
        "Number of Paths",
        min_value=5,
        max_value=100,
        value=20
    )

    if st.button("Generate Simulations"):

        simulation_payload = {
            **payload,
            "n_simulations": n_paths
        }

        response = call_put_api(
            "/simulate",
            simulation_payload
        )

        if response:
            components.html(
                response.text,
                height=650,
                scrolling=True
            )


# =============================
# TAB 3 : CONVERGENCE
# =============================

with tab3:

    st.header("Convergence Analysis")

    st.write(
        "Compare Monte Carlo estimates with the "
        "analytical Black-Scholes price."
    )

    if st.button("Analyze Convergence"):

        response = call_put_api(
            "/convergence",
            payload
        )

        if response:
            components.html(
                response.text,
                height=650,
                scrolling=True
            )


# =============================
# TAB 4 : COMPARISON
# =============================

with tab4:

    st.header("Variance Reduction Comparison")

    if st.button("Compare Methods"):

        response = call_put_api(
            "/compare",
            payload
        )

        if response:
            results = response.json()

            st.subheader("Variance Results")

            variance_data = {
                "Method": [
                    "Monte Carlo Classic",
                    "Antithetic Variates",
                    "Control Variate",
                    "Quasi-Monte Carlo (Sobol)"
                ],
                "Variance": [
                    results["variance_mc"],
                    results["variance_av"],
                    results["variance_cv"],
                    results["variance_sobol"]
                ]
            }

            df = pd.DataFrame(variance_data)

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.subheader("Variance Reduction")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Antithetic Reduction",
                    f"{results['variance_reduction avec variable antithetic']:.2f}%"
                )

            with col2:
                st.metric(
                    "Control Variate Reduction",
                    f"{results['variance_reduction avec variable de control']:.2f}%"
                )

            with col3:
                st.metric(
                    "Sobol Reduction",
                    f"{results['variance_reduction avec Sobol']:.2f}%"
                )


# =============================
# TAB 5 : PERFORMANCE METRICS
# =============================

with tab5:

    st.header("Pricing Performance")

    if st.button("Calculate Performance Metrics"):

        response = call_put_api(
            "/metrics",
            payload
        )

        if response:

            results = response.json()

            df = pd.DataFrame(results).T

            df.index.name = "Pricing Method"

            st.subheader("Performance Table")

            st.dataframe(
                df.style.format({
                    "estimated_price": "{:.6f}",
                    "absolute_error": "{:.6f}",
                    "relative_error": "{:.4f}%",
                    "execution_time": "{:.6f} s"
                }),
                use_container_width=True
            )

            st.subheader("Execution Time")

            st.bar_chart(
                df["execution_time"]
            )

            st.subheader("Absolute Pricing Error")

            st.bar_chart(
                df["absolute_error"]
            )

st.divider()

st.caption(
    "Adaptive Monte Carlo Engine | Quantitative Finance Project"
)

# =============================
# TAB 6 : DELTA
# =============================

with tab6:
    st.subheader("📈 Greeks Sensitivity Analysis")

    # 1. Les Greeks disponibles
    greeks = {
        "Delta": "delta",
        "Gamma": "gamma",
        "Vega": "vega",
        "Theta": "theta",
        "Rho": "rho"
    }

    # 2. Les méthodes de pricing
    methods = {
        "Monte Carlo Classic": "classic",
        "Antithetic Variates": "antithetic",
        "Control Variate": "control",
        "Quasi-Monte Carlo (Sobol)": "sobol",
        "Black-Scholes (analytique)": "black_scholes"
    }

    # 3. Sélection du Greek
    selected_greeks = st.selectbox(
        "Select Greek",
        list(greeks.keys()),
        key="selected_greek"
    )

    st.write(f"Greek choisi : **{selected_greeks}**")

    # 4. Sélection de la méthode
    selected_method = st.selectbox(
        "Select Pricing Method",
        list(methods.keys()),
        key="selected_pricing_method"
    )

    st.write(f"Pricing Method : **{selected_method}**")

    # 5. Récupération des clés
    greek_key = greeks[selected_greeks]
    method_key = methods[selected_method]

    # 6. Préparer les paramètres
    greek_payload = {
        **payload,
        "method": method_key
    }

    # 7. Calcul du Greek
    if st.button(f"Calculate {selected_greeks}"):

        response = call_put_api(
            f"/greeks/{greek_key}",
            greek_payload
        )

        if response is not None:

            greek_result = response.json()

            value = greek_result[selected_greeks]

            st.metric(
                label=selected_greeks,
                value=f"{value:.6f}"
            )

            st.success(f"{selected_greeks} calculated successfully!")

            # 8. Tracer la courbe de sensibilité
            st.subheader(f"{selected_greeks} Curve")

            response_curve = call_put_api(
                f"/greeks/{greek_key}-curve",
                greek_payload
            )

            if response_curve is not None:

                st.components.v1.html(
                    response_curve.text,
                    height=600,
                    scrolling=True
                )