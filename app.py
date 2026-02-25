import streamlit as st
import pandas as pd

st.set_page_config(page_title="Universal EV Weekly Planner", layout="wide", page_icon="🌱")

# --- STILE E TITOLO ---
st.title("🌱 Universal EV Weekly Planner")
st.markdown("""
Questa applicazione aiuta ogni conducente di auto elettrica a pianificare le ricariche settimanali, 
monitorare i costi e visualizzare il contributo ambientale in termini di CO2 risparmiata.
""")

# --- SIDEBAR: CONFIGURAZIONE ---
st.sidebar.header("1. Parametri Veicolo")
modello_auto = st.sidebar.text_input("Nome Modello Auto:", "La mia Auto Elettrica")
capacita_batteria = st.sidebar.number_input("Capacità Batteria (kWh):", min_value=10.0, value=43.0, step=1.0)
consumo_medio = st.sidebar.number_input("Consumo Medio (kWh/km):", min_value=0.05, value=0.18, step=0.01, help="Es: 0.18 per 18kWh/100km")

st.sidebar.header("2. Costi e Sicurezza")
costo_kwh = st.sidebar.number_input("Costo Energia (€/kWh):", min_value=0.0, value=0.60, step=0.05)
soglia_sicurezza = st.sidebar.slider("Soglia Batteria Minima (%)", 5, 40, 20)

st.sidebar.header("3. Parametri Ambientali")
# Media europea emissioni auto termica: circa 120g CO2/km
co2_termica = st.sidebar.number_input("Emissioni auto termica media (g/km):", value=120)

# --- PROGRAMMAZIONE SETTIMANALE ---
st.header("Pianificazione Settimanale")
giorni = ["Lunedì", "Martedì", "Mercoledì", "Giovedì", "Venerdì", "Sabato", "Domenica"]
dati_settimana = []

cols = st.columns(7)
for i, g in enumerate(giorni):
    with cols[i]:
        km = st.number_input(f"Km {g}", min_value=0, value=0, key=f"km_{g}")
        dati_settimana.append({"giorno": g, "km": km})

# --- LOGICA DI CALCOLO ---
livello_batt = 100.0
risultati = []
totale_km = 0
totale_costo = 0.0

for d in dati_settimana:
    energia_consumata = d["km"] * consumo_medio
    percentuale_persa = (energia_consumata / capacita_batteria) * 100
    
    livello_prima = livello_batt
    livello_dopo = livello_prima - percentuale_persa
    
    azione = "✅ OK"
    costo_ricarica = 0.0
    
    if livello_dopo < soglia_sicurezza:
        azione = "⚡ RICARICA"
        energia_da_caricare = capacita_batteria * (100 - livello_dopo) / 100
        costo_ricarica = energia_da_caricare * costo_kwh
        totale_costo += costo_ricarica
        livello_dopo = 100.0
    
    risultati.append({
        "Giorno": d["giorno"],
        "Km": d["km"],
        "Batteria": f"{int(max(0, livello_dopo))}%",
        "Azione": azione,
        "Costo": f"€ {costo_ricarica:.2f}"
    })
    livello_batt = livello_dopo
    totale_km += d["km"]

# --- RISULTATI E CO2 ---
co2_risparmiata = (totale_km * co2_termica) / 1000 # in kg

st.divider()
c1, c2, c3 = st.columns(3)
with c1:
    st.metric("Distanza Totale", f"{totale_km} km")
with c2:
    st.metric("Spesa Energia Totale", f"€ {totale_costo:.2f}")
with c3:
    st.metric("CO2 Risparmiata", f"{co2_risparmiata:.2f} kg", delta="Ambiente", delta_color="normal")

st.table(pd.DataFrame(risultati))

st.success(f"Grazie alla tua {modello_auto}, questa settimana hai evitato l'emissione di {co2_risparmiata:.2f} kg di CO2 nell'atmosfera!")
