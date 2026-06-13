import streamlit as st
import pandas as pd
import plotly.express as px

# Configurazione ottimizzata per schermi mobile
st.set_page_config(page_title="SafeFees - Costi Investimento", page_icon="📱", layout="centered")

# --- STILE LIGHT MODE PERSONALIZZATO ---
st.markdown("""
    <style>
    /* Sfondo principale chiaro */
    .stApp { background-color: #f8fafc; color: #0f172a; }
    
    /* Stile delle card dei risultati */
    .metric-card {
        background-color: #ffffff;
        padding: 16px;
        border-radius: 12px;
        margin-bottom: 12px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    .metric-label { font-size: 11px; color: #64748b; font-weight: 600; letter-spacing: 0.5px; }
    .metric-value { font-size: 22px; font-weight: 800; color: #0f172a; margin-top: 4px; }
    
    /* Input e bottoni più visibili su sfondo chiaro */
    .stButton>button { background-color: #2563eb !important; color: white !important; border-radius: 8px; }
    </style>
""", unsafe_allow_html=True)

# Inizializzazione dello stato del portafoglio
if "portafoglio" not in st.session_state:
    st.session_state.portafoglio = []

st.title("📊 Calcolatore Costi Investimenti")
st.subheader("Analizza l'impatto di ETF, BTP e Polizze in pochi tocchi")
st.write("---")

# --- SEZIONE INPUT ---
st.markdown("### 📥 Aggiungi un Investimento")

tipo_asset = st.selectbox("Tipo di asset:", ["ETF", "BTP (Titoli di Stato)", "Polizza Assicurativa / Fondo"])
capitale = st.number_input("Capitale Investito (€):", min_value=0, step=1000, value=5000)

if tipo_asset == "BTP (Titoli di Stato)":
    st.info("ℹ️ I BTP non hanno costi di gestione annuali (TER = 0%).")
    ter = 0.0
    nome_asset = st.text_input("Nome o codice BTP (Opzionale):", value="BTP")
    
elif tipo_asset == "Polizza Assicurativa / Fondo":
    nome_asset = st.text_input("Nome della Polizza / Fondo:", placeholder="es. Polizza Vita Ramo I")
    ter = st.slider("Costo annuo trattenuto (%):", min_value=0.0, max_value=5.0, value=2.0, step=0.1)
    
else:  # ETF
    nome_asset = st.text_input("Codice ISIN dell'ETF:", placeholder="es. IE00B4L5Y983").upper().strip()
    db_veloce = {"IE00B4L5Y983": 0.20, "IE00B3RBWM25": 0.22, "FR0010168783": 0.30}
    
    if nome_asset in db_veloce:
        ter = db_veloce[nome_asset]
        st.success(f"TER trovato: {ter}%")
    else:
        ter = st.number_input("TER inserito manualmente (%):", min_value=0.0, max_value=3.0, value=0.20, step=0.05)

# Bottone inserimento
if st.button("✨ Aggiungi al Portafoglio", use_container_width=True):
    if nome_asset:
        st.session_state.portafoglio.append({
            "Strumento": nome_asset,
            "Tipo": tipo_asset,
            "Capitale (€)": capitale,
            "TER (%)": ter,
            "Costo Annuo (€)": capitale * (ter / 100)
        })
        st.success("Aggiunto!")
        st.rerun()
    else:
        st.error("Inserisci un nome o un codice ISIN valido!")

# --- VISUALIZZAZIONE DATI ---
if len(st.session_state.portafoglio) > 0:
    st.write("---")
    df = pd.DataFrame(st.session_state.portafoglio)
    
    totale_capitale = df["Capitale (€)"].sum()
    totale_costi_euro = df["Costo Annuo (€)"].sum()
    ter_medio_ponderato = (totale_costi_euro / totale_capitale) * 100 if totale_capitale > 0 else 0
    
    # Colore dinamico della barra del TER in base a quanto è caro
    colore_ter = "#ef4444" if ter_medio_ponderato > 1.2 else "#10b981"
    
    # Cards in Light Mode
    st.markdown(f"""
    <div class="metric-card" style="border-left: 5px solid #2563eb;">
        <div class="metric-label">CAPITALE INVESTITO TOTALE</div>
        <div class="metric-value">{totale_capitale:,.2f} €</div>
    </div>
    <div class="metric-card" style="border-left: 5px solid {colore_ter};">
        <div class="metric-label">TER / COSTO MEDIO PONDERATO</div>
        <div class="metric-value">{ter_medio_ponderato:.2f} %</div>
    </div>
    <div class="metric-card" style="border-left: 5px solid #f59e0b;">
        <div class="metric-label">PRELIEVO COSTI ANNUALE STIMATO</div>
        <div class="metric-value">{totale_costi_euro:,.2f} € / anno</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Grafico a torta (Tema chiaro)
    st.markdown("### 📊 Impatto dei costi sui tuoi titoli")
    fig = px.pie(df, values="Costo Annuo (€)", names="Strumento", hole=0.4, 
                 color_discrete_sequence=px.colors.sequential.Blues_r)
    fig.update_layout(
        margin=dict(t=10, b=10, l=10, r=10), 
        height=260, 
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color="#0f172a"
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Tabella
    st.dataframe(df[["Strumento", "Capitale (€)", "TER (%)"]], use_container_width=True, hide_index=True)
    
    if st.button("🗑️ Svuota Portafoglio", use_container_width=True):
        st.session_state.portafoglio = []
        st.rerun()

# --- FOOTER FIRMATO CON INSTAGRAM ---
st.write("---")
st.markdown("""
    <div style="text-align: center; padding: 10px; color: #64748b; font-size: 14px;">
        Sviluppato con ❤️ • Seguimi su Instagram: <br>
        <a href="https://instagram.com/gianluca.segreto" target="_blank" 
           style="color: #e1306c; font-weight: bold; text-decoration: none; font-size: 16px;">
           📸 @gianluca.segreto
        </a>
    </div>
""", unsafe_allow_html=True)
