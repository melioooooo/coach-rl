"""
visualizer.py — Génération des graphiques Plotly pour le dashboard Streamlit.
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from typing import Optional

# ──────────────────────────────────────────────────────────────
# Constantes du terrain Rocket League (en unités UE)
# ──────────────────────────────────────────────────────────────
FIELD_X = 4096   # demi-largeur
FIELD_Y = 5120   # demi-longueur
GOAL_WIDTH = 893
GOAL_HEIGHT = 642

# Palette de couleurs par équipe
BLUE_COLOR = "#4A9EFF"
ORANGE_COLOR = "#FF7A20"
BALL_COLOR = "#FFFFFF"
FIELD_COLOR = "#0F1923"
LINE_COLOR = "rgba(255,255,255,0.15)"

PLAYER_COLORS = [BLUE_COLOR, ORANGE_COLOR, "#A855F7", "#22C55E", "#F59E0B", "#EC4899"]


def _field_layout() -> dict:
    """Retourne les paramètres de mise en page communes pour les vues terrain."""
    return dict(
        xaxis=dict(range=[-FIELD_X - 200, FIELD_X + 200], showgrid=False, zeroline=False,
                   title="X (gauche ← → droite)", color="rgba(255,255,255,0.5)"),
        yaxis=dict(range=[-FIELD_Y - 200, FIELD_Y + 200], showgrid=False, zeroline=False,
                   title="Y (défense ← → attaque)", color="rgba(255,255,255,0.5)"),
        plot_bgcolor=FIELD_COLOR,
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="white"),
        showlegend=True,
        legend=dict(bgcolor="rgba(0,0,0,0.5)", bordercolor="rgba(255,255,255,0.2)", borderwidth=1),
        margin=dict(l=40, r=40, t=40, b=40),
    )


def _draw_field_shapes() -> list:
    """Génère les formes SVG représentant le terrain (lignes, cages, demi-terrain)."""
    shapes = [
        # Contour du terrain
        dict(type="rect", x0=-FIELD_X, y0=-FIELD_Y, x1=FIELD_X, y1=FIELD_Y,
             line=dict(color=LINE_COLOR, width=2), fillcolor="rgba(0,0,0,0)"),
        # Ligne médiane
        dict(type="line", x0=-FIELD_X, y0=0, x1=FIELD_X, y1=0,
             line=dict(color=LINE_COLOR, width=1, dash="dash")),
        # Cage bleue (bas, Y négatif)
        dict(type="rect", x0=-GOAL_WIDTH, y0=-FIELD_Y, x1=GOAL_WIDTH, y1=-FIELD_Y - 200,
             line=dict(color=BLUE_COLOR, width=2), fillcolor=f"rgba(74,158,255,0.15)"),
        # Cage orange (haut, Y positif)
        dict(type="rect", x0=-GOAL_WIDTH, y0=FIELD_Y, x1=GOAL_WIDTH, y1=FIELD_Y + 200,
             line=dict(color=ORANGE_COLOR, width=2), fillcolor=f"rgba(255,122,32,0.15)"),
    ]
    return shapes


# ──────────────────────────────────────────────────────────────
# GRAPHIQUE 1 : Heatmap de positionnement 2D
# ──────────────────────────────────────────────────────────────

def plot_heatmap(df: pd.DataFrame, player: str, is_orange: bool = False) -> go.Figure:
    """
    Génère une heatmap de densité 2D du positionnement d'un joueur sur le terrain.
    """
    if player not in df.columns.get_level_values(0):
        return go.Figure()

    p_df = df[player][["pos_x", "pos_y"]].dropna()

    color = ORANGE_COLOR if is_orange else BLUE_COLOR
    colorscale = [
        [0, "rgba(0,0,0,0)"],
        [0.3, f"rgba({int(color[1:3], 16)},{int(color[3:5], 16)},{int(color[5:7], 16)},0.2)"],
        [1, color],
    ]

    fig = go.Figure()
    # Heatmap densité
    fig.add_trace(go.Histogram2dContour(
        x=p_df["pos_x"],
        y=p_df["pos_y"],
        colorscale=colorscale,
        showscale=False,
        ncontours=20,
        line=dict(width=0),
        name=player,
    ))
    # Points de position
    fig.add_trace(go.Scattergl(
        x=p_df["pos_x"],
        y=p_df["pos_y"],
        mode="markers",
        marker=dict(size=2, color=color, opacity=0.15),
        name=f"{player} (positions)",
        showlegend=False,
    ))

    fig.update_layout(
        title=dict(text=f"🗺️ Heatmap — {player}", font=dict(size=16, color="white")),
        shapes=_draw_field_shapes(),
        **_field_layout()
    )
    return fig


def plot_all_players_heatmap(df: pd.DataFrame, players: list[str], is_orange: dict) -> go.Figure:
    """
    Heatmap comparative de tous les joueurs sur le même terrain.
    """
    fig = go.Figure()

    for i, player in enumerate(players):
        if player not in df.columns.get_level_values(0):
            continue
        p_df = df[player][["pos_x", "pos_y"]].dropna()
        orange = is_orange.get(player, False)
        color = ORANGE_COLOR if orange else BLUE_COLOR

        fig.add_trace(go.Scattergl(
            x=p_df["pos_x"],
            y=p_df["pos_y"],
            mode="markers",
            marker=dict(size=2, color=color, opacity=0.2),
            name=f"{player} ({'🟠 Orange' if orange else '🔵 Bleu'})",
        ))

    # Position moyenne par joueur
    for player in players:
        if player not in df.columns.get_level_values(0):
            continue
        p_df = df[player][["pos_x", "pos_y"]].dropna()
        orange = is_orange.get(player, False)
        color = ORANGE_COLOR if orange else BLUE_COLOR
        fig.add_trace(go.Scatter(
            x=[p_df["pos_x"].mean()],
            y=[p_df["pos_y"].mean()],
            mode="markers+text",
            marker=dict(size=18, color=color, symbol="star", line=dict(color="white", width=2)),
            text=[player],
            textposition="top center",
            textfont=dict(size=12, color="white"),
            name=f"Centre de gravité — {player}",
            showlegend=False,
        ))

    fig.update_layout(
        title=dict(text="🗺️ Positionnement comparatif des joueurs", font=dict(size=16, color="white")),
        shapes=_draw_field_shapes(),
        **_field_layout()
    )
    return fig


# ──────────────────────────────────────────────────────────────
# GRAPHIQUE 2 : Évolution du boost dans le temps
# ──────────────────────────────────────────────────────────────

def plot_boost_timeline(df: pd.DataFrame, players: list[str], is_orange: dict) -> go.Figure:
    """
    Courbe d'évolution du boost (%) de chaque joueur sur la durée du match.
    """
    fig = go.Figure()

    game_time = df["game"]["time"].dropna() if "game" in df.columns.get_level_values(0) else None

    for i, player in enumerate(players):
        if player not in df.columns.get_level_values(0):
            continue
        p_df = df[player]
        if "boost" not in p_df.columns:
            continue

        boost = p_df["boost"].dropna() / 2.55
        orange = is_orange.get(player, False)
        color = ORANGE_COLOR if orange else BLUE_COLOR

        # Utiliser le temps de jeu comme axe X si disponible
        if game_time is not None:
            x_vals = game_time.reindex(boost.index)
            x_title = "Temps (secondes)"
        else:
            x_vals = boost.index
            x_title = "Frame"

        fig.add_trace(go.Scatter(
            x=x_vals,
            y=boost,
            mode="lines",
            name=f"{player} ({'🟠' if orange else '🔵'})",
            line=dict(color=color, width=1.5),
            opacity=0.9,
            fill="tozeroy",
            fillcolor=f"rgba({int(color[1:3], 16)},{int(color[3:5], 16)},{int(color[5:7], 16)},0.1)",
        ))

    fig.update_layout(
        title=dict(text="⚡ Évolution du boost dans le temps", font=dict(size=16, color="white")),
        xaxis=dict(title=x_title, color="rgba(255,255,255,0.5)", showgrid=True,
                   gridcolor="rgba(255,255,255,0.08)"),
        yaxis=dict(title="Boost (%)", range=[0, 105], color="rgba(255,255,255,0.5)",
                   showgrid=True, gridcolor="rgba(255,255,255,0.08)"),
        plot_bgcolor="rgba(15,25,35,1)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="white"),
        legend=dict(bgcolor="rgba(0,0,0,0.5)", bordercolor="rgba(255,255,255,0.2)", borderwidth=1),
        margin=dict(l=40, r=40, t=50, b=40),
        hovermode="x unified",
    )
    return fig


# ──────────────────────────────────────────────────────────────
# GRAPHIQUE 3 : Positions au moment des buts concédés
# ──────────────────────────────────────────────────────────────

def plot_goal_positions(goal_data: list[dict], is_orange: dict) -> Optional[go.Figure]:
    """
    Affiche les positions des joueurs au moment de chaque but concédé
    sur une vue du terrain.
    """
    if not goal_data:
        return None

    fig = go.Figure()
    fig.update_layout(
        title=dict(text="🥅 Positions au moment des buts", font=dict(size=16, color="white")),
        shapes=_draw_field_shapes(),
        **_field_layout()
    )

    for idx, goal in enumerate(goal_data):
        goal_num = idx + 1
        positions = goal.get("positions", {})
        ball = goal.get("ball")

        # Dessiner la balle
        if ball:
            fig.add_trace(go.Scatter(
                x=[ball["x"]], y=[ball["y"]],
                mode="markers+text",
                marker=dict(size=16, color=BALL_COLOR, symbol="circle",
                            line=dict(color="gray", width=2)),
                text=[f"⚽ But #{goal_num}"],
                textposition="top center",
                textfont=dict(size=10, color="white"),
                name=f"Balle — But #{goal_num}",
            ))

        # Dessiner les joueurs
        for player, pos in positions.items():
            orange = is_orange.get(player, False)
            color = ORANGE_COLOR if orange else BLUE_COLOR
            fig.add_trace(go.Scatter(
                x=[pos["x"]], y=[pos["y"]],
                mode="markers+text",
                marker=dict(size=14, color=color, symbol="diamond",
                            line=dict(color="white", width=1.5)),
                text=[f"{player[:8]}"],
                textposition="bottom center",
                textfont=dict(size=9, color="white"),
                name=f"{player} — But #{goal_num}",
            ))

    return fig


# ──────────────────────────────────────────────────────────────
# GRAPHIQUE 4 : Radar des stats globales par joueur
# ──────────────────────────────────────────────────────────────

def plot_player_radar(
    boost_stats: pd.DataFrame,
    speed_stats: pd.DataFrame,
    json_data: dict,
) -> go.Figure:
    """
    Graphique radar comparant les joueurs sur plusieurs dimensions normalisées.
    """
    fig = go.Figure()
    categories = ["Boost moyen", "Temps 0 boost\n(inversé)", "Vitesse\nSuper Sonic", "Buts", "Saves", "Assists"]

    all_players_json = {p["name"]: p for p in json_data.get("players", [])}

    for i, row in boost_stats.iterrows():
        player = row["Joueur"]
        p_json = all_players_json.get(player, {})

        boost_score = min(row["Boost moyen (%)"] / 100 * 100, 100)
        zero_boost_inv = max(0, 100 - row["Temps à 0 boost (%)"] * 4)  # Inversé : moins = mieux

        speed_row = speed_stats[speed_stats["Joueur"] == player]
        supersonic = float(speed_row["Temps super sonic (%)"].values[0]) if not speed_row.empty else 0
        speed_score = min(supersonic * 2, 100)

        # Stats depuis JSON (normalisées sur 100)
        goals = p_json.get("goals", 0) * 20
        saves = p_json.get("saves", 0) * 25
        assists = p_json.get("assists", 0) * 20

        values = [boost_score, zero_boost_inv, speed_score, min(goals, 100), min(saves, 100), min(assists, 100)]
        values.append(values[0])  # Fermer le radar

        color = ORANGE_COLOR if i == 1 else BLUE_COLOR

        fig.add_trace(go.Scatterpolar(
            r=values,
            theta=categories + [categories[0]],
            fill="toself",
            name=player,
            line=dict(color=color, width=2),
            fillcolor=f"rgba({int(color[1:3], 16)},{int(color[3:5], 16)},{int(color[5:7], 16)},0.15)",
        ))

    fig.update_layout(
        title=dict(text="📊 Profil des joueurs", font=dict(size=16, color="white")),
        polar=dict(
            bgcolor="rgba(15,25,35,1)",
            radialaxis=dict(visible=True, range=[0, 100], color="rgba(255,255,255,0.3)",
                            gridcolor="rgba(255,255,255,0.1)"),
            angularaxis=dict(color="rgba(255,255,255,0.6)", gridcolor="rgba(255,255,255,0.1)"),
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="white"),
        legend=dict(bgcolor="rgba(0,0,0,0.5)", bordercolor="rgba(255,255,255,0.2)", borderwidth=1),
        margin=dict(l=40, r=40, t=60, b=40),
    )
    return fig


# ──────────────────────────────────────────────────────────────
# GRAPHIQUE 5 : Trajectoire de la balle
# ──────────────────────────────────────────────────────────────

def plot_ball_trajectory(df: pd.DataFrame) -> go.Figure:
    """
    Trace la trajectoire de la balle sur le match (vue 2D Y/Z pour voir les airs).
    """
    fig = go.Figure()

    if "ball" not in df.columns.get_level_values(0):
        return fig

    ball_df = df["ball"][["pos_x", "pos_y", "pos_z"]].dropna()

    # Dégradé de couleur selon le temps
    n = len(ball_df)
    colors = [f"hsl({int(220 + 140 * i / max(n, 1))}, 80%, 60%)" for i in range(n)]

    fig.add_trace(go.Scattergl(
        x=ball_df["pos_y"],
        y=ball_df["pos_z"],
        mode="lines",
        line=dict(color="rgba(255,255,255,0.4)", width=1),
        name="Trajectoire balle",
        showlegend=False,
    ))
    fig.add_trace(go.Scattergl(
        x=ball_df["pos_y"],
        y=ball_df["pos_z"],
        mode="markers",
        marker=dict(size=2, color=list(range(n)), colorscale="Plasma", opacity=0.6),
        name="Position balle",
        showlegend=True,
    ))

    fig.update_layout(
        title=dict(text="⚽ Trajectoire de la balle (Vue latérale Y/Z)", font=dict(size=16, color="white")),
        xaxis=dict(title="Y (défense → attaque)", color="rgba(255,255,255,0.5)",
                   showgrid=True, gridcolor="rgba(255,255,255,0.08)"),
        yaxis=dict(title="Z (hauteur)", range=[0, 2100], color="rgba(255,255,255,0.5)",
                   showgrid=True, gridcolor="rgba(255,255,255,0.08)"),
        plot_bgcolor="rgba(15,25,35,1)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="white"),
        margin=dict(l=40, r=40, t=50, b=40),
    )

    # Ligne de hauteur de voiture (~100 UE)
    fig.add_hline(y=100, line=dict(color="rgba(255,255,255,0.2)", dash="dot"),
                  annotation_text="Sol", annotation_font_color="rgba(255,255,255,0.4)")

    return fig
