"""
parser.py — Chargement et parsing des replays Rocket League via carball.
Un fichier = une responsabilité : extraire les données brutes d'un replay.
"""

import os
import sys
import carball
import pandas as pd
from typing import Optional

# Silence carball warnings during import
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)


def parse_replay(replay_path: str) -> Optional[dict]:
    """
    Parse un fichier .replay et retourne un dictionnaire contenant :
    - 'json'       : dict des métadonnées et statistiques (format carball)
    - 'df'         : pd.DataFrame MultiIndex avec les données frame-par-frame
    - 'manager'    : l'objet AnalysisManager brut de carball
    - 'players'    : liste des noms de joueurs
    - 'is_orange'  : dict {nom: bool} indiquant l'équipe de chaque joueur
    - 'goals'      : liste des buts depuis les métadonnées JSON
    - 'demos'      : liste des démolitions depuis les métadonnées JSON

    Retourne None si le parsing échoue.
    """
    if not os.path.exists(replay_path):
        raise FileNotFoundError(f"Replay introuvable : {replay_path}")

    try:
        manager = carball.analyze_replay_file(replay_path)
        json_data = manager.get_json_data()
        df = manager.get_data_frame()
    except Exception as e:
        raise RuntimeError(f"Erreur lors du parsing du replay : {e}")

    # Extraire les joueurs et leur équipe depuis le DataFrame (colonnes MultiIndex)
    all_cols = df.columns.get_level_values(0).unique().tolist()
    reserved = {"ball", "game"}
    players = [c for c in all_cols if c not in reserved]

    # Construire le dict {joueur: is_orange} depuis le JSON
    is_orange = {}
    for p in json_data.get("players", []):
        name = p.get("name", "")
        # isOrange peut être absent si 1v1 training replay (valeur 0 = bleu par défaut)
        is_orange[name] = bool(p.get("isOrange", 0))

    # Listes d'événements
    goals = json_data.get("gameMetadata", {}).get("goals", [])
    demos = json_data.get("demos", [])

    return {
        "json": json_data,
        "df": df,
        "manager": manager,
        "players": players,
        "is_orange": is_orange,
        "goals": goals,
        "demos": demos,
    }


def scan_replay_folder(folder_path: str) -> list[str]:
    """
    Scanne un dossier et retourne la liste des chemins de fichiers .replay trouvés,
    triés du plus récent au plus ancien (par date de modification).
    """
    if not os.path.isdir(folder_path):
        return []
    files = [
        os.path.join(folder_path, f)
        for f in os.listdir(folder_path)
        if f.lower().endswith(".replay")
    ]
    files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
    return files
