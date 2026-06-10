"""
app.py — Dashboard principal Coach RL (Streamlit)
Lance avec : venv/bin/python -m streamlit run app.py
"""

import os
import sys
import time
import streamlit as st

# ─── Config de la page (doit être le premier appel Streamlit) ───
st.set_page_config(
    page_title="Coach RL — Analyse de Replays",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Injection CSS premium ───────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Rajdhani:wght@600;700&display=swap');

/* Reset & base */
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* Background */
.stApp {
    background: linear-gradient(135deg, #0a0f1a 0%, #0d1525 40%, #0a1020 100%);
    min-height: 100vh;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1525 0%, #111927 100%);
    border-right: 1px solid rgba(255,255,255,0.06);
}

/* Header principal */
.rl-header {
    background: linear-gradient(135deg, rgba(74,158,255,0.15) 0%, rgba(255,122,32,0.1) 100%);
    border: 1px solid rgba(74,158,255,0.2);
    border-radius: 16px;
    padding: 24px 32px;
    margin-bottom: 24px;
    text-align: center;
}
.rl-header h1 {
    font-family: 'Rajdhani', sans-serif;
    font-size: 2.8rem;
    font-weight: 700;
    background: linear-gradient(90deg, #4A9EFF, #FF7A20);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
    line-height: 1.1;
}
.rl-header p {
    color: rgba(255,255,255,0.55);
    font-size: 0.95rem;
    margin: 8px 0 0 0;
}

/* Cards métriques */
.metric-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 16px 20px;
    text-align: center;
    transition: border-color 0.2s;
}
.metric-card:hover { border-color: rgba(74,158,255,0.4); }
.metric-value {
    font-family: 'Rajdhani', sans-serif;
    font-size: 2.2rem;
    font-weight: 700;
    color: #4A9EFF;
    line-height: 1;
}
.metric-label {
    font-size: 0.78rem;
    color: rgba(255,255,255,0.4);
    margin-top: 4px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}

/* Score banner */
.score-banner {
    background: linear-gradient(135deg, rgba(74,158,255,0.12) 0%, rgba(15,25,35,0.8) 50%, rgba(255,122,32,0.12) 100%);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 16px;
    padding: 20px 32px;
    text-align: center;
    margin-bottom: 20px;
}
.score-teams {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 32px;
    font-family: 'Rajdhani', sans-serif;
}
.team-blue { color: #4A9EFF; font-size: 1.5rem; font-weight: 700; }
.team-orange { color: #FF7A20; font-size: 1.5rem; font-weight: 700; }
.score-main { font-size: 3.5rem; font-weight: 800; color: white; line-height: 1; }
.score-sep { color: rgba(255,255,255,0.3); font-size: 3rem; }
.match-meta { color: rgba(255,255,255,0.4); font-size: 0.82rem; margin-top: 8px; }

/* Conseil cards */
.advice-card {
    border-radius: 12px;
    padding: 16px 20px;
    margin-bottom: 12px;
    border-left: 4px solid;
}
.advice-critical {
    background: rgba(239,68,68,0.08);
    border-color: #EF4444;
}
.advice-warning {
    background: rgba(245,158,11,0.08);
    border-color: #F59E0B;
}
.advice-good {
    background: rgba(34,197,94,0.08);
    border-color: #22C55E;
}
.advice-title {
    font-weight: 600;
    font-size: 0.95rem;
    color: white;
    margin-bottom: 6px;
}
.advice-detail {
    font-size: 0.83rem;
    color: rgba(255,255,255,0.65);
    line-height: 1.55;
}

/* Section headers */
.section-header {
    font-family: 'Rajdhani', sans-serif;
    font-size: 1.4rem;
    font-weight: 700;
    color: white;
    border-bottom: 2px solid rgba(74,158,255,0.3);
    padding-bottom: 8px;
    margin: 24px 0 16px 0;
}

/* Tabs styling */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(255,255,255,0.04);
    border-radius: 10px;
    padding: 4px;
    border: 1px solid rgba(255,255,255,0.08);
    gap: 4px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 7px;
    color: rgba(255,255,255,0.5) !important;
    font-weight: 500;
    padding: 8px 20px;
}
.stTabs [aria-selected="true"] {
    background: rgba(74,158,255,0.2) !important;
    color: white !important;
}

/* DataFrames */
.stDataFrame { border-radius: 10px; overflow: hidden; }

/* Boutons */
.stButton > button {
    background: linear-gradient(135deg, #4A9EFF, #2563EB);
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 600;
    padding: 10px 24px;
    transition: all 0.2s;
    width: 100%;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #60AEFF, #3B82F6);
    transform: translateY(-1px);
    box-shadow: 0 4px 15px rgba(74,158,255,0.3);
}

/* File uploader */
.stFileUploader {
    background: rgba(255,255,255,0.03);
    border: 2px dashed rgba(74,158,255,0.3);
    border-radius: 12px;
    padding: 8px;
}

/* Hide Streamlit branding */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header { visibility: hidden; }

/* Progress & spinner */
.stSpinner > div { border-top-color: #4A9EFF !important; }

/* Select boxes */
.stSelectbox > div > div {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 8px;
    color: white;
}
</style>
""", unsafe_allow_html=True)

# ─── Imports modules locaux ──────────────────────────────────────
sys.path.insert(0, os.path.dirname(__file__))
from src.parser import parse_replay, scan_replay_folder
from src.stats import (
    compute_boost_stats, compute_positioning, compute_speed_stats,
    generate_coaching_advice, get_match_summary, get_player_positions_at_goal
)
from src.visualizer import (
    plot_heatmap, plot_all_players_heatmap, plot_boost_timeline,
    plot_goal_positions, plot_player_radar, plot_ball_trajectory
)


# ─── Header ─────────────────────────────────────────────────────
st.markdown("""
<div class="rl-header">
    <h1>🚀 COACH RL</h1>
    <p>Analyse avancée de replays Rocket League · 2v2 GC2 Focus</p>
</div>
""", unsafe_allow_html=True)


# ─── Sidebar : Sélection du replay ──────────────────────────────
with st.sidebar:
    st.markdown("### 📁 Charger un Replay")

    # Option 1 : Upload direct
    uploaded_file = st.file_uploader(
        "Glisse un fichier .replay",
        type=["replay"],
        help="Fichiers .replay issus de Rocket League"
    )

    st.markdown("---")

    # Option 2 : Dossier local
    st.markdown("### 📂 Dossier local")
    folder_input = st.text_input(
        "Chemin du dossier",
        value=os.path.join(os.path.dirname(__file__), "replays"),
        placeholder="/chemin/vers/tes/replays",
    )

    local_replays = []
    selected_local = None
    if folder_input and os.path.isdir(folder_input):
        local_replays = scan_replay_folder(folder_input)
        if local_replays:
            replay_names = [os.path.basename(p) for p in local_replays]
            selected_idx = st.selectbox(
                f"Replays trouvés ({len(local_replays)})",
                range(len(replay_names)),
                format_func=lambda i: replay_names[i],
            )
            selected_local = local_replays[selected_idx]
            st.markdown(f"<span style='color:rgba(255,255,255,0.4);font-size:0.75rem;'>📄 {replay_names[selected_idx]}</span>", unsafe_allow_html=True)
        else:
            st.warning("Aucun .replay dans ce dossier.")

    st.markdown("---")
    analyze_btn = st.button("⚡ Analyser le Replay", use_container_width=True)

    st.markdown("""
    <div style='margin-top: 32px; padding: 12px; background: rgba(255,255,255,0.03); border-radius: 8px; border: 1px solid rgba(255,255,255,0.06);'>
        <div style='font-size: 0.72rem; color: rgba(255,255,255,0.35); line-height: 1.6;'>
            <b style='color:rgba(255,255,255,0.5)'>Coach RL v1.0</b><br>
            Parser : carball (sprocket)<br>
            Stack : Streamlit · Plotly · Pandas<br>
            Focus : 2v2 · GC2
        </div>
    </div>
    """, unsafe_allow_html=True)


# ─── Logique principale ──────────────────────────────────────────

def display_analysis(replay_path: str, tmp_path: str = None):
    """Affiche l'analyse complète d'un replay."""

    with st.spinner("🔄 Parsing du replay en cours..."):
        try:
            data = parse_replay(replay_path)
        except Exception as e:
            st.error(f"❌ Erreur lors du parsing : {e}")
            return

    df = data["df"]
    json_data = data["json"]
    players = data["players"]
    is_orange = data["is_orange"]
    goals = data["goals"]
    demos = data["demos"]

    # ── Résumé du match ──────────────────────────────────────────
    summary = get_match_summary(json_data)

    st.markdown(f"""
    <div class="score-banner">
        <div class="score-teams">
            <div class="team-blue">🔵 Équipe Bleue</div>
            <div>
                <span class="score-main">{summary['score_blue']}</span>
                <span class="score-sep"> — </span>
                <span class="score-main">{summary['score_orange']}</span>
            </div>
            <div class="team-orange">Équipe Orange 🟠</div>
        </div>
        <div class="match-meta">
            🗺️ {summary['map']} &nbsp;·&nbsp; ⏱️ {summary['duration']} &nbsp;·&nbsp; 🎮 {summary['playlist']} &nbsp;·&nbsp; 👥 {summary['team_size']}v{summary['team_size']}
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Métriques rapides ────────────────────────────────────────
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{summary["score_blue"]} — {summary["score_orange"]}</div><div class="metric-label">Score final</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{len(goals)}</div><div class="metric-label">Buts au total</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{len(demos)}</div><div class="metric-label">Démolitions</div></div>', unsafe_allow_html=True)
    with c4:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{len(players)}</div><div class="metric-label">Joueurs détectés</div></div>', unsafe_allow_html=True)
    with c5:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{summary["duration"]}</div><div class="metric-label">Durée</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Calcul des stats ─────────────────────────────────────────
    boost_stats = compute_boost_stats(df, players)
    positioning = compute_positioning(df, players)
    speed_stats = compute_speed_stats(df, players)
    goal_positions = get_player_positions_at_goal(df, goals, players)

    goals_conceded = summary["score_blue"] + summary["score_orange"]  # total buts (approx)
    demos_received = len(demos)

    advices = generate_coaching_advice(
        boost_stats, positioning, speed_stats,
        goals_conceded, demos_received,
        json_data, is_orange, goal_positions
    )

    # ── Onglets ──────────────────────────────────────────────────
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🎯 Coaching & Conseils",
        "⚡ Boost & Stats",
        "🗺️ Heatmaps",
        "🥅 Buts & Événements",
        "📊 Profil Joueurs",
    ])

    # ═══════════════════════════════════════════════════════════════
    # ONGLET 1 : COACHING & CONSEILS
    # ═══════════════════════════════════════════════════════════════
    with tab1:
        st.markdown('<div class="section-header">🎯 Conseils de coaching personnalisés</div>', unsafe_allow_html=True)

        # Grouper par sévérité
        critiques = [a for a in advices if a["severity"] == "critical"]
        warnings = [a for a in advices if a["severity"] == "warning"]
        bons = [a for a in advices if a["severity"] == "good"]

        if critiques:
            st.markdown("#### 🔴 Points critiques à corriger")
            for adv in critiques:
                st.markdown(f"""
                <div class="advice-card advice-critical">
                    <div class="advice-title">{adv['icon']} {adv['title']}</div>
                    <div class="advice-detail">{adv['detail']}</div>
                </div>
                """, unsafe_allow_html=True)

        if warnings:
            st.markdown("#### 🟡 Points à améliorer")
            for adv in warnings:
                st.markdown(f"""
                <div class="advice-card advice-warning">
                    <div class="advice-title">{adv['icon']} {adv['title']}</div>
                    <div class="advice-detail">{adv['detail']}</div>
                </div>
                """, unsafe_allow_html=True)

        if bons:
            st.markdown("#### 🟢 Points positifs")
            for adv in bons:
                st.markdown(f"""
                <div class="advice-card advice-good">
                    <div class="advice-title">{adv['icon']} {adv['title']}</div>
                    <div class="advice-detail">{adv['detail']}</div>
                </div>
                """, unsafe_allow_html=True)

        if not advices:
            st.info("Aucun conseil généré. Le replay ne contient peut-être pas assez de données.")

    # ═══════════════════════════════════════════════════════════════
    # ONGLET 2 : BOOST & STATS
    # ═══════════════════════════════════════════════════════════════
    with tab2:
        st.markdown('<div class="section-header">⚡ Statistiques de Boost</div>', unsafe_allow_html=True)
        st.dataframe(boost_stats, use_container_width=True, hide_index=True)

        st.markdown('<div class="section-header">🚀 Vitesse & Super Sonic</div>', unsafe_allow_html=True)
        st.dataframe(speed_stats, use_container_width=True, hide_index=True)

        st.markdown('<div class="section-header">📈 Évolution du boost</div>', unsafe_allow_html=True)
        fig_boost = plot_boost_timeline(df, players, is_orange)
        st.plotly_chart(fig_boost, use_container_width=True)

        st.markdown('<div class="section-header">🏟️ Stats par joueur (depuis le replay)</div>', unsafe_allow_html=True)
        player_rows = []
        for p in json_data.get("players", []):
            player_rows.append({
                "Joueur": p.get("name", "?"),
                "Équipe": "🟠 Orange" if p.get("isOrange", 0) else "🔵 Bleu",
                "Score": p.get("score", 0),
                "Buts": p.get("goals", 0),
                "Assists": p.get("assists", 0),
                "Saves": p.get("saves", 0),
                "Tirs": p.get("shots", 0),
            })
        if player_rows:
            import pandas as pd
            st.dataframe(pd.DataFrame(player_rows), use_container_width=True, hide_index=True)

    # ═══════════════════════════════════════════════════════════════
    # ONGLET 3 : HEATMAPS
    # ═══════════════════════════════════════════════════════════════
    with tab3:
        st.markdown('<div class="section-header">🗺️ Positionnement des joueurs</div>', unsafe_allow_html=True)

        st.markdown("**Vue comparative (tous les joueurs)**")
        fig_all = plot_all_players_heatmap(df, players, is_orange)
        st.plotly_chart(fig_all, use_container_width=True)

        st.dataframe(positioning, use_container_width=True, hide_index=True)

        if players:
            st.markdown("**Heatmap individuelle**")
            selected_player = st.selectbox(
                "Choisir un joueur",
                players,
                key="heatmap_player_select"
            )
            fig_ind = plot_heatmap(df, selected_player, is_orange.get(selected_player, False))
            st.plotly_chart(fig_ind, use_container_width=True)

        st.markdown('<div class="section-header">⚽ Trajectoire de la balle</div>', unsafe_allow_html=True)
        fig_ball = plot_ball_trajectory(df)
        st.plotly_chart(fig_ball, use_container_width=True)

    # ═══════════════════════════════════════════════════════════════
    # ONGLET 4 : BUTS & ÉVÉNEMENTS
    # ═══════════════════════════════════════════════════════════════
    with tab4:
        st.markdown('<div class="section-header">🥅 Positions au moment des buts</div>', unsafe_allow_html=True)

        if goal_positions:
            fig_goals = plot_goal_positions(goal_positions, is_orange)
            if fig_goals:
                st.plotly_chart(fig_goals, use_container_width=True)

            st.markdown("**Détail des buts**")
            for i, g in enumerate(goal_positions):
                with st.expander(f"⚽ But #{i+1} — Frame {g['frame']}"):
                    st.markdown(f"**Marqueur (ID):** `{g['scorer_id']}`")
                    if g['ball']:
                        b = g['ball']
                        st.markdown(f"**Position balle :** X={b['x']:.0f}, Y={b['y']:.0f}, Z={b['z']:.0f}")
                    st.markdown("**Positions joueurs (au moment du but) :**")
                    for player, pos in g['positions'].items():
                        team = "🟠 Orange" if is_orange.get(player, False) else "🔵 Bleu"
                        st.markdown(f"- **{player}** ({team}) : X={pos['x']:.0f}, Y={pos['y']:.0f}, Z={pos['z']:.0f}")
        else:
            st.info("Aucun but trouvé dans ce replay.")

        st.markdown('<div class="section-header">💥 Démolitions</div>', unsafe_allow_html=True)
        if demos:
            import pandas as pd
            demo_rows = []
            for d in demos:
                demo_rows.append({
                    "Frame": d.get("frameNumber", "?"),
                    "Attaquant (ID)": d.get("attackerId", {}).get("id", "?")[:12],
                    "Victime (ID)": d.get("victimId", {}).get("id", "?")[:12],
                })
            st.dataframe(pd.DataFrame(demo_rows), use_container_width=True, hide_index=True)
        else:
            st.info("Aucune démolition dans ce replay.")

    # ═══════════════════════════════════════════════════════════════
    # ONGLET 5 : PROFIL JOUEURS
    # ═══════════════════════════════════════════════════════════════
    with tab5:
        st.markdown('<div class="section-header">📊 Profil radar des joueurs</div>', unsafe_allow_html=True)
        fig_radar = plot_player_radar(boost_stats, speed_stats, json_data)
        st.plotly_chart(fig_radar, use_container_width=True)

        st.markdown('<div class="section-header">📋 Camera Settings</div>', unsafe_allow_html=True)
        cam_rows = []
        for p in json_data.get("players", []):
            cam = p.get("cameraSettings", {})
            cam_rows.append({
                "Joueur": p.get("name", "?"),
                "FOV": cam.get("fieldOfView", "?"),
                "Distance": cam.get("distance", "?"),
                "Hauteur": cam.get("height", "?"),
                "Angle": cam.get("pitch", "?"),
                "Raideur": cam.get("stiffness", "?"),
                "Vitesse pivotement": cam.get("swivelSpeed", "?"),
            })
        if cam_rows:
            import pandas as pd
            st.dataframe(pd.DataFrame(cam_rows), use_container_width=True, hide_index=True)

    # Nettoyage du fichier temporaire
    if tmp_path and os.path.exists(tmp_path):
        os.remove(tmp_path)


# ─── Point d'entrée ──────────────────────────────────────────────

replay_to_analyze = None
tmp_file_path = None

if analyze_btn:
    if uploaded_file is not None:
        # Sauvegarder le fichier uploadé temporairement
        tmp_file_path = os.path.join(os.path.dirname(__file__), "replays", f"_tmp_{uploaded_file.name}")
        os.makedirs(os.path.dirname(tmp_file_path), exist_ok=True)
        with open(tmp_file_path, "wb") as f:
            f.write(uploaded_file.read())
        replay_to_analyze = tmp_file_path
    elif selected_local:
        replay_to_analyze = selected_local
    else:
        st.warning("⚠️ Aucun replay sélectionné. Glisse un fichier ou sélectionne un replay dans ton dossier.")

if replay_to_analyze:
    display_analysis(replay_to_analyze, tmp_path=tmp_file_path if tmp_file_path else None)
else:
    # ── Page d'accueil (aucun replay chargé) ──────────────────────
    st.markdown("""
    <div style='text-align:center; padding: 60px 20px;'>
        <div style='font-size: 5rem; margin-bottom: 16px;'>🏎️</div>
        <h2 style='font-family: Rajdhani, sans-serif; font-size: 1.8rem; color: rgba(255,255,255,0.7); font-weight: 600;'>
            Prêt à analyser tes replays ?
        </h2>
        <p style='color: rgba(255,255,255,0.35); max-width: 500px; margin: 12px auto 0; font-size: 0.9rem; line-height: 1.6;'>
            Glisse un fichier <code style='background:rgba(255,255,255,0.08); padding: 2px 6px; border-radius: 4px;'>.replay</code>
            dans la sidebar ou sélectionne un replay depuis ton dossier local, puis clique sur
            <strong style='color: #4A9EFF;'>Analyser le Replay</strong>.
        </p>
        <div style='display: flex; justify-content: center; gap: 40px; margin-top: 48px; flex-wrap: wrap;'>
            <div style='text-align: center;'>
                <div style='font-size: 2rem;'>⚡</div>
                <div style='color: rgba(255,255,255,0.5); font-size: 0.82rem; margin-top: 6px;'>Stats Boost</div>
            </div>
            <div style='text-align: center;'>
                <div style='font-size: 2rem;'>🗺️</div>
                <div style='color: rgba(255,255,255,0.5); font-size: 0.82rem; margin-top: 6px;'>Heatmaps</div>
            </div>
            <div style='text-align: center;'>
                <div style='font-size: 2rem;'>🎯</div>
                <div style='color: rgba(255,255,255,0.5); font-size: 0.82rem; margin-top: 6px;'>Conseils Coach</div>
            </div>
            <div style='text-align: center;'>
                <div style='font-size: 2rem;'>🥅</div>
                <div style='color: rgba(255,255,255,0.5); font-size: 0.82rem; margin-top: 6px;'>Analyse des Buts</div>
            </div>
            <div style='text-align: center;'>
                <div style='font-size: 2rem;'>📊</div>
                <div style='color: rgba(255,255,255,0.5); font-size: 0.82rem; margin-top: 6px;'>Profil Joueurs</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
