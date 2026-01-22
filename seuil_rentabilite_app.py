import streamlit as st
import plotly.graph_objects as go
import pandas as pd
try:
    import gspread
    from google.oauth2.service_account import Credentials
    SHEETS_AVAILABLE = True
except ImportError:
    SHEETS_AVAILABLE = False

st.set_page_config(page_title="Seuil de Rentabilité", layout="wide")

# Style CSS pour le fond
st.markdown("""
    <style>
    .stApp {
        background-color: #f5f5f0;
    }
    .stSidebar {
        background-color: #e8e8e0;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("🍽️💄 L'App-Mandier")
st.markdown("<small>by Arnaud Delalande</small>", unsafe_allow_html=True)
st.markdown("#### Collection Rentabilité | Module 1 : Seuil de Rentabilité")
st.markdown("*Outils Pédagogiques Interactifs - Lycée Hôtelier L'Amandier*")
st.markdown("---")

# Sidebar avec les curseurs
st.sidebar.header("🎛️ Mode de travail")

# Scénarios pré-définis (pourront être chargés depuis Google Sheets)
scenarios = {
    "Mode libre": {"prix": 10, "cout_var": 3, "cf": 1300, "quantites": 150},
    "Food Truck Burgers": {"prix": 12, "cout_var": 5, "cf": 1070, "quantites": 150},
    "Bar à Cocktails": {"prix": 8.5, "cout_var": 3.1, "cf": 2340, "quantites": 200},
    "Bar à Jeux": {"prix": 10, "cout_var": 3, "cf": 1300, "quantites": 180},
    "Salon Toilettage": {"prix": 35, "cout_var": 5, "cf": 1300, "quantites": 50},
    "Service Traiteur": {"prix": 450, "cout_var": 160, "cf": 1300, "quantites": 10},
    "Restaurant Bistrot": {"prix": 30, "cout_var": 12, "cf": 7000, "quantites": 300}
}

mode_scenario = st.sidebar.selectbox(
    "Choisis un scénario :",
    list(scenarios.keys())
)

st.sidebar.markdown("---")
st.sidebar.header("📊 Paramètres")

# Charger les valeurs du scénario sélectionné
scenario_actuel = scenarios[mode_scenario]

if mode_scenario == "Mode libre":
    # Mode libre : curseurs modifiables
    prix_vente = st.sidebar.slider("Prix de vente unitaire (€)", 0, 50, scenario_actuel["prix"], 1)
    cout_variable = st.sidebar.slider("Coût variable unitaire (€)", 0, prix_vente, scenario_actuel["cout_var"], 1)
    charges_fixes = st.sidebar.slider("Charges fixes mensuelles (€)", 0, 5000, scenario_actuel["cf"], 50)
    quantites = st.sidebar.slider("Quantités vendues", 0, 500, scenario_actuel["quantites"], 10)
else:
    # Mode scénario : afficher les valeurs, curseurs modifiables mais initialisés
    st.sidebar.info(f"📋 Scénario : **{mode_scenario}**")
    prix_vente = st.sidebar.slider("Prix de vente unitaire (€)", 0, 50, scenario_actuel["prix"], 1)
    cout_variable = st.sidebar.slider("Coût variable unitaire (€)", 0, prix_vente, scenario_actuel["cout_var"], 1)
    charges_fixes = st.sidebar.slider("Charges fixes mensuelles (€)", 0, 10000, scenario_actuel["cf"], 50)
    quantites = st.sidebar.slider("Quantités vendues", 0, 1000, scenario_actuel["quantites"], 10)

st.sidebar.markdown("---")
st.sidebar.header("📊 Échelle graphique")
echelle_max = st.sidebar.slider("Échelle max graphique (€)", 1000, 20000, 5000, 500)

# Calculs automatiques
ca = prix_vente * quantites
cv_total = cout_variable * quantites
mcv_total = ca - cv_total
mcv_unitaire = prix_vente - cout_variable
tmcv = (mcv_unitaire / prix_vente * 100) if prix_vente > 0 else 0

# Calcul du seuil
if mcv_unitaire > 0:
    seuil_quantite = charges_fixes / mcv_unitaire
    seuil_ca = seuil_quantite * prix_vente
else:
    seuil_quantite = 0
    seuil_ca = 0

resultat = mcv_total - charges_fixes

# Affichage des indicateurs clés
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("MCV unitaire", f"{mcv_unitaire:.2f} €")
with col2:
    st.metric("TMCV", f"{tmcv:.1f} %")
with col3:
    st.metric("Seuil (unités)", f"{seuil_quantite:.0f}")
with col4:
    st.metric("Seuil (€)", f"{seuil_ca:.0f} €")

# Ligne d'infos supplémentaires
col5, col6, col7, col8 = st.columns(4)
with col5:
    st.metric("CA actuel", f"{ca:.0f} €", delta=f"{(ca - seuil_ca):.0f} €" if ca >= seuil_ca else f"{(ca - seuil_ca):.0f} €")
with col6:
    st.metric("MCV réalisée", f"{mcv_total:.0f} €")
with col7:
    st.metric("Charges fixes", f"{charges_fixes:.0f} €")
with col8:
    st.metric("Résultat", f"{resultat:.0f} €", delta_color="normal" if resultat >= 0 else "inverse")

st.markdown("---")

# Graphique principal : CA vs Décomposition
fig = go.Figure()

# Barre 1 : CA total
fig.add_trace(go.Bar(
    name='Chiffre d\'affaires',
    x=['CA'],
    y=[ca],
    marker_color='#3498db',
    text=[f'<b>{ca:.0f}€</b>'],
    textposition='outside',
    textfont=dict(size=18, color='#3498db'),
    width=0.4
))

# Barre 2 : Charges variables (bas)
fig.add_trace(go.Bar(
    name='Charges variables',
    x=['Décomposition'],
    y=[cv_total],
    marker_color='#e74c3c',
    text=[f'<b>CV: {cv_total:.0f}€</b><br>({(cv_total/ca*100):.0f}%)'] if ca > 0 else ['0€'],
    textposition='inside',
    textfont=dict(size=16, color='white'),
    width=0.4
))

# Barre 2 : MCV (haut, empilée)
fig.add_trace(go.Bar(
    name='Marge sur CV',
    x=['Décomposition'],
    y=[mcv_total],
    marker_color='#2ecc71',
    text=[f'<b>MCV: {mcv_total:.0f}€</b><br>TMCV: {tmcv:.0f}%'],
    textposition='inside',
    textfont=dict(size=16, color='white'),
    width=0.4
))

fig.update_layout(
    barmode='stack',
    title="CA vs Décomposition (CV + MCV)",
    xaxis_title="",
    yaxis_title="Montant (€)",
    height=400,
    showlegend=True,
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    yaxis=dict(range=[0, echelle_max]),
    margin=dict(t=60, b=40, l=50, r=20),
    plot_bgcolor='rgba(245, 245, 240, 0.5)',
    paper_bgcolor='rgba(245, 245, 240, 0.3)'
)

st.plotly_chart(fig, use_container_width=True)

# Graphique du résultat
st.markdown("### 💰 Résultat d'exploitation")

# Graphique résultat plus compact
fig_resultat = go.Figure()

fig_resultat.add_trace(go.Bar(
    x=['MCV'],
    y=[mcv_total],
    name='Marge sur CV',
    marker_color='#2ecc71',
    text=[f'<b>{mcv_total:.0f}€</b>'],
    textposition='outside',
    textfont=dict(size=16, color='#2ecc71'),
    width=0.3
))

fig_resultat.add_trace(go.Bar(
    x=['Charges fixes'],
    y=[charges_fixes],
    name='Charges fixes',
    marker_color='#e67e22',
    text=[f'<b>{charges_fixes:.0f}€</b>'],
    textposition='outside',
    textfont=dict(size=16, color='#e67e22'),
    width=0.3
))

fig_resultat.add_trace(go.Bar(
    x=['Résultat'],
    y=[resultat],
    name='Résultat',
    marker_color='#27ae60' if resultat >= 0 else '#c0392b',
    text=[f'<b>{resultat:.0f}€</b>'],
    textposition='outside',
    textfont=dict(size=16, color='#27ae60' if resultat >= 0 else '#c0392b'),
    width=0.3
))

fig_resultat.update_layout(
    title="MCV - Charges fixes = Résultat",
    yaxis_title="Montant (€)",
    height=300,
    showlegend=False,
    yaxis=dict(range=[min(-echelle_max*0.2, resultat-500), echelle_max*0.8]),
    margin=dict(t=60, b=40, l=50, r=20),
    plot_bgcolor='rgba(245, 245, 240, 0.5)',
    paper_bgcolor='rgba(245, 245, 240, 0.3)'
)

col_graph, col_info = st.columns([2, 1])

with col_graph:
    st.plotly_chart(fig_resultat, use_container_width=True)

with col_info:
    st.markdown("#### 📈 Analyse")
    
    if resultat > 0:
        st.success(f"✅ **Bénéfice : {resultat:.0f}€**")
        st.write(f"Seuil dépassé de **{(ca - seuil_ca):.0f}€**")
        st.write(f"Marge sécurité : **{((ca - seuil_ca)/ca*100):.1f}%**")
    elif resultat == 0:
        st.info("⚖️ **Seuil atteint**")
        st.write("Ni gain ni perte")
    else:
        st.error(f"❌ **Perte : {resultat:.0f}€**")
        st.write(f"Manque : **{(seuil_quantite - quantites):.0f} ventes**")
        st.write(f"Soit **{(seuil_ca - ca):.0f}€** de CA")

# Graphique évolution selon quantités
st.markdown("### 📉 Évolution du résultat selon les ventes")

quantites_range = list(range(0, int(seuil_quantite * 2) + 50, 10))
resultats_range = [(q * mcv_unitaire) - charges_fixes for q in quantites_range]

fig_evolution = go.Figure()

fig_evolution.add_trace(go.Scatter(
    x=quantites_range,
    y=resultats_range,
    mode='lines',
    name='Résultat',
    line=dict(color='#3498db', width=3),
    fill='tonexty'
))

# Ligne du seuil
fig_evolution.add_hline(y=0, line_dash="dash", line_color="red", 
                        annotation_text=f"Seuil: {seuil_quantite:.0f} unités")

# Point actuel
fig_evolution.add_trace(go.Scatter(
    x=[quantites],
    y=[resultat],
    mode='markers+text',
    name='Position actuelle',
    marker=dict(size=15, color='red'),
    text=[f'{quantites} unités<br>{resultat:.0f}€'],
    textposition='top center',
    textfont=dict(size=14, color='red')
))

fig_evolution.update_layout(
    xaxis_title="Quantités vendues",
    yaxis_title="Résultat (€)",
    height=320,
    showlegend=True,
    margin=dict(t=40, b=40, l=50, r=20),
    plot_bgcolor='rgba(245, 245, 240, 0.5)',
    paper_bgcolor='rgba(245, 245, 240, 0.3)'
)

st.plotly_chart(fig_evolution, use_container_width=True)

# Instructions compactes
with st.expander("ℹ️ Mode d'emploi"):
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("""
        **Curseurs disponibles :**
        - Prix de vente unitaire
        - Coût variable unitaire
        - Charges fixes mensuelles
        - Quantités vendues
        - Échelle max des graphiques
        """)
    with col_b:
        st.markdown("""
        **Graphiques :**
        - Décomposition CA = CV + MCV
        - Calcul du résultat
        - Évolution selon ventes
        - Point de seuil visualisé
        """)

