import json
from pathlib import Path
from time import time_ns

SCORES_FILE = Path(__file__).resolve().with_name("scores.json")

def get_scores():
    try:
        with SCORES_FILE.open("r", encoding="utf-8") as fichier:
            scores = json.load(fichier)
        if not isinstance(scores, dict) or any(type(v) is not int or v < 0 for v in scores.values()):
            raise ValueError("Format des scores invalide")
        return scores
    except FileNotFoundError:
        return {}
    except (ValueError, UnicodeError):
        SCORES_FILE.rename(SCORES_FILE.with_name(f"scores-corrompus-{time_ns()}.json"))
        return {}

def save_scores(scores):
    temporaire = SCORES_FILE.with_suffix(".tmp")
    with temporaire.open("w", encoding="utf-8") as fichier:
        json.dump(scores, fichier, indent=4)
    temporaire.replace(SCORES_FILE)

def add_point(joueur):
    scores = get_scores()

    joueur = str(joueur)

    if joueur not in scores:
        scores[joueur] = 0

    scores[joueur] += 10

    save_scores(scores)

    return scores[joueur]
