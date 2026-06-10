"""
stats.py — Calcul de statistiques avancées et génération de conseils de coaching.
"""

import pandas as pd
import numpy as np
from typing import Optional


# ──────────────────────────────────────────────────────────────
# SECTION 1 : Extraction des stats de boost
# ──────────────────────────────────────────────────────────────

def compute_boost_stats(df: pd.DataFrame, players: list[str]) -> pd.DataFrame:
    """
    Calcule les statistiques de boost pour chaque joueur :
    - boost_collected : nombre de pads ramassés
    - avg_boost       : boost moyen sur le match (0-100)
    - time_0_boost    : % du temps avec 0 boost
    - time_100_boost  : % du temps avec boost plein
    """
    rows = []
    for player in players:
        if player not in df.columns.get_level_values(0):
            continue
        p_df = df[player]
        boost_series = p_df["boost"].dropna() / 2.55  # Normaliser en 0–100

        collected = int(p_df["boost_collect"].dropna().sum()) if "boost_collect" in p_df.columns else 0
        avg_boost = round(boost_series.mean(), 1) if not boost_series.empty else 0
        time_0 = round((boost_series < 5).mean() * 100, 1) if not boost_series.empty else 0
        time_100 = round((boost_series > 95).mean() * 100, 1) if not boost_series.empty else 0

        rows.append({
            "Joueur": player,
            "Boost collecté (pads)": collected,
            "Boost moyen (%)": avg_boost,
            "Temps à 0 boost (%)": time_0,
            "Temps à 100% boost (%)": time_100,
        })
    return pd.DataFrame(rows)


# ──────────────────────────────────────────────────────────────
# SECTION 2 : Positionnement moyen
# ──────────────────────────────────────────────────────────────

def compute_positioning(df: pd.DataFrame, players: list[str]) -> pd.DataFrame:
    """
    Calcule le positionnement moyen (X, Y, Z) par joueur.
    Y positif = côté orange, Y négatif = côté bleu.
    """
    rows = []
    for player in players:
        if player not in df.columns.get_level_values(0):
            continue
        p_df = df[player]
        rows.append({
            "Joueur": player,
            "Pos X moy": round(p_df["pos_x"].mean(), 0) if "pos_x" in p_df.columns else 0,
            "Pos Y moy (attaque+/défense-)": round(p_df["pos_y"].mean(), 0) if "pos_y" in p_df.columns else 0,
            "Pos Z moy": round(p_df["pos_z"].mean(), 0) if "pos_z" in p_df.columns else 0,
        })
    return pd.DataFrame(rows)


def get_player_positions_at_goal(
    df: pd.DataFrame,
    goals: list[dict],
    players: list[str],
    window: int = 30
) -> list[dict]:
    """
    Pour chaque but concédé, retourne les positions de tous les joueurs
    dans les `window` frames précédant le but.
    """
    results = []
    game_df = df["game"] if "game" in df.columns.get_level_values(0) else None

    for goal in goals:
        frame = goal.get("frameNumber", 0)
        start = max(0, frame - window)

        positions = {}
        for player in players:
            if player not in df.columns.get_level_values(0):
                continue
            p_df = df[player]
            window_df = p_df.loc[start:frame]
            if window_df.empty:
                continue
            last = window_df.iloc[-1]
            positions[player] = {
                "x": float(last.get("pos_x", 0)),
                "y": float(last.get("pos_y", 0)),
                "z": float(last.get("pos_z", 0)),
            }

        # Position de la balle au moment du but
        ball_pos = None
        if "ball" in df.columns.get_level_values(0):
            ball_row = df["ball"].loc[frame:frame]
            if not ball_row.empty:
                r = ball_row.iloc[0]
                ball_pos = {
                    "x": float(r.get("pos_x", 0)),
                    "y": float(r.get("pos_y", 0)),
                    "z": float(r.get("pos_z", 0)),
                }

        results.append({
            "frame": frame,
            "scorer_id": goal.get("playerId", {}).get("id", ""),
            "positions": positions,
            "ball": ball_pos,
        })
    return results


# ──────────────────────────────────────────────────────────────
# SECTION 3 : Vitesse & Super Sonic
# ──────────────────────────────────────────────────────────────

def compute_speed_stats(df: pd.DataFrame, players: list[str]) -> pd.DataFrame:
    """
    Calcule les statistiques de vitesse :
    - Vitesse max (UE/s → km/h : ÷ 27.78 pour approximation)
    - % du temps en super sonic (≥ 2200 UE/s)
    """
    rows = []
    for player in players:
        if player not in df.columns.get_level_values(0):
            continue
        p_df = df[player]
        if "vel_x" not in p_df.columns:
            continue

        speed = np.sqrt(p_df["vel_x"]**2 + p_df["vel_y"]**2 + p_df["vel_z"]**2).dropna()
        max_speed = round(speed.max() / 27.78, 0) if not speed.empty else 0
        time_supersonic = round((speed >= 2200).mean() * 100, 1) if not speed.empty else 0

        rows.append({
            "Joueur": player,
            "Vitesse max (km/h)": max_speed,
            "Temps super sonic (%)": time_supersonic,
        })
    return pd.DataFrame(rows)


# ──────────────────────────────────────────────────────────────
# SECTION 4 : Moteur de conseils de coaching
# ──────────────────────────────────────────────────────────────

def generate_coaching_advice(
    boost_stats: pd.DataFrame,
    positioning: pd.DataFrame,
    speed_stats: pd.DataFrame,
    goals_conceded: int,
    demos_received: int,
    json_data: dict,
    is_orange: dict,
    goal_positions: list[dict],
) -> list[dict]:
    """
    Génère une liste de conseils de coaching contextuels basés sur les statistiques.
    Chaque conseil a :
    - 'category' : catégorie (Boost, Positioning, Rotation, Mental...)
    - 'severity'  : 'critical' | 'warning' | 'good'
    - 'icon'      : emoji
    - 'title'     : titre court
    - 'detail'    : explication détaillée
    """
    advices = []

    # Récupérer les stats depuis les DataFrames
    for _, row in boost_stats.iterrows():
        player = row["Joueur"]
        time_0 = row["Temps à 0 boost (%)"]
        avg_boost = row["Boost moyen (%)"]
        time_100 = row["Temps à 100% boost (%)"]

        # ── Boost critique (souvent à vide) ──
        if time_0 > 25:
            advices.append({
                "category": "Boost",
                "severity": "critical",
                "icon": "⚡",
                "player": player,
                "title": f"[{player}] Trop souvent à 0 boost ({time_0}% du match)",
                "detail": (
                    f"Tu passes **{time_0}%** du temps de jeu sans boost. À GC2, ça veut dire "
                    "que tu es vulnérable sur les duels et que tu n'es pas en mesure de couvrir ton coéquipier. "
                    "**Conseils :** Priorise les grands pads (100) lors de tes retours défensifs. "
                    "Apprends les patterns de rotation pour passer sur un pad à chaque retour en zone."
                )
            })
        elif time_0 > 15:
            advices.append({
                "category": "Boost",
                "severity": "warning",
                "icon": "⚡",
                "player": player,
                "title": f"[{player}] Gestion du boost perfectible ({time_0}% à vide)",
                "detail": (
                    f"Tu passes **{time_0}%** du temps sans boost. C'est un peu élevé. "
                    "Essaie de viser < 10% sur du 2v2 GC. "
                    "**Conseil :** Surveille tes rotations et collecte les petits pads (12) lors de tes déplacements."
                )
            })
        else:
            advices.append({
                "category": "Boost",
                "severity": "good",
                "icon": "⚡",
                "player": player,
                "title": f"[{player}] Bonne gestion du boost ({time_0}% à vide)",
                "detail": f"Tu maintiens bien ton boost avec seulement **{time_0}%** du temps à vide. Continue ainsi !"
            })

        # ── Boost moyen trop bas ──
        if avg_boost < 30:
            advices.append({
                "category": "Boost",
                "severity": "warning",
                "icon": "🔋",
                "player": player,
                "title": f"[{player}] Boost moyen faible ({avg_boost}%)",
                "detail": (
                    f"Ton boost moyen est de **{avg_boost}%**, ce qui est en-dessous de la moyenne GC (~35-45%). "
                    "Cela peut indiquer que tu dépenses ton boost trop vite ou que tu ne collectes pas assez souvent. "
                    "**Conseil :** Utilise le boost par impulsions courtes plutôt qu'en continu."
                )
            })

    # ── Positionnement ──
    for _, row in positioning.iterrows():
        player = row["Joueur"]
        pos_y = row["Pos Y moy (attaque+/défense-)"]
        team_is_orange = is_orange.get(player, False)

        # En 2s, une position Y trop avancée pour l'équipe = risque défensif
        # Orange : pos_y > 0 = côté défensif orange (derrière), pos_y < 0 = côté bleu
        # Blue   : pos_y < 0 = côté défensif bleu (derrière), pos_y > 0 = côté orange

        # Vérifier si le joueur joue trop agressif (trop loin de sa cage)
        if team_is_orange and pos_y < -1000:
            advices.append({
                "category": "Positionnement",
                "severity": "warning",
                "icon": "🗺️",
                "player": player,
                "title": f"[{player}] Positionnement trop offensif",
                "detail": (
                    f"En tant que joueur Orange, ton positionnement moyen Y est **{pos_y}** "
                    "(tu te retrouves souvent du côté de l'adversaire). "
                    "En 2v2, une équipe bien positionnée doit toujours avoir un shadow en retrait. "
                    "**Conseil :** Travaille ta rotation arrière après chaque challenge offensif."
                )
            })
        elif not team_is_orange and pos_y > 1000:
            advices.append({
                "category": "Positionnement",
                "severity": "warning",
                "icon": "🗺️",
                "player": player,
                "title": f"[{player}] Positionnement trop offensif",
                "detail": (
                    f"En tant que joueur Bleu, ton positionnement moyen Y est **{pos_y}** "
                    "(tu te retrouves souvent du côté adverse). "
                    "**Conseil :** Après un challenge, reviens immédiatement en position de shadow."
                )
            })

    # ── Buts concédés ──
    if goals_conceded >= 3:
        advices.append({
            "category": "Défense",
            "severity": "critical",
            "icon": "🛡️",
            "player": "Équipe",
            "title": f"Beaucoup de buts concédés ({goals_conceded})",
            "detail": (
                f"**{goals_conceded} buts concédés** dans ce match. Regarde les heatmaps "
                "des positions au moment de chaque but pour identifier si c'est un problème "
                "de rotation (les deux joueurs qui montent en même temps) ou de défense en cage "
                "(cage laissée ouverte). En 2v2, le principe de base est : si ton coéquipier challenge, tu dois être en shadow."
            )
        })
    elif goals_conceded >= 1:
        advices.append({
            "category": "Défense",
            "severity": "warning",
            "icon": "🛡️",
            "player": "Équipe",
            "title": f"{goals_conceded} but(s) concédé(s) — analyse les positions",
            "detail": (
                "Inspecte les positions des joueurs sur les heatmaps des buts concédés. "
                "Si les deux joueurs sont en attaque au moment du but, c'est un problème de rotation. "
                "**Conseil clé en 2s :** Ne montez jamais à deux sur le même centre."
            )
        })

    # ── Démolitions reçues ──
    if demos_received >= 2:
        advices.append({
            "category": "Survie",
            "severity": "warning",
            "icon": "💥",
            "player": "Équipe",
            "title": f"Démolitions reçues : {demos_received}",
            "detail": (
                f"Tu/Vous avez été démoli(s) **{demos_received} fois**. "
                "Les démolitions en 2v2 sont particulièrement pénalisantes car elles laissent "
                "ton coéquipier seul pendant plusieurs secondes. "
                "**Conseil :** Sur les 50/50 en zone haute pression, dévie plutôt que de chercher à centrer."
            )
        })

    # ── Vitesse ──
    for _, row in speed_stats.iterrows():
        player = row["Joueur"]
        supersonic = row["Temps super sonic (%)"]

        if supersonic > 30:
            advices.append({
                "category": "Mécanique",
                "severity": "warning",
                "icon": "🚀",
                "player": player,
                "title": f"[{player}] Trop de temps en super sonic ({supersonic}%)",
                "detail": (
                    f"Tu passes **{supersonic}%** du temps en super sonic. Bien que la vitesse soit importante, "
                    "aller à pleine vitesse en permanence en 2v2 rend tes rotations moins lisibles pour ton coéquipier "
                    "et peut te faire louper des ajustements décisifs. "
                    "**Conseil :** Varie ta vitesse en fonction du contexte : lent en attente, rapide sur le challenge."
                )
            })
        elif supersonic < 5:
            advices.append({
                "category": "Mécanique",
                "severity": "warning",
                "icon": "🐢",
                "player": player,
                "title": f"[{player}] Peu de super sonic ({supersonic}%)",
                "detail": (
                    f"Tu ne vas que rarement en super sonic ({supersonic}% du temps). "
                    "En 2v2, la pression avec la vitesse est essentielle pour déstabiliser la défense adverse. "
                    "**Conseil :** Utilise le boost offensivement sur les flancs pour forcer l'adversaire à reculer."
                )
            })

    return advices


def get_match_summary(json_data: dict) -> dict:
    """
    Retourne un résumé du match depuis les métadonnées JSON.
    """
    meta = json_data.get("gameMetadata", {})
    score = meta.get("score", {})
    players = json_data.get("players", [])

    duration = meta.get("length", 0)
    minutes = int(duration // 60)
    seconds = int(duration % 60)

    return {
        "map": meta.get("map", "Inconnue"),
        "playlist": meta.get("playlist", "Inconnue"),
        "duration": f"{minutes}:{seconds:02d}",
        "score_blue": score.get("team0Score", 0),
        "score_orange": score.get("team1Score", 0),
        "goals": meta.get("goals", []),
        "players": players,
        "team_size": meta.get("teamSize", 2),
    }
