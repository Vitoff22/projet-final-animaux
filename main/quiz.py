class Quiz:
    """Classe pour représenter un quiz."""

    def __init__(self, question, choix, reponse):
        self.question = question
        self.choix = choix
        self.reponse = reponse

    def verifier_reponse(self, reponse_joueur):
        return reponse_joueur == self.reponse


quiz1 = Quiz(
    "Quel est le plus grand animal terrestre ?",
    ["Lion", "Éléphant", "Girafe", "Gazelle"],
    "Éléphant"
)


quiz2 = Quiz(
    "Quel est l'animal le plus rapide parmi ces choix ?",
    ["Lion", "Éléphant", "Girafe", "Gazelle"],
    "Gazelle"
)

quiz3 = Quiz(
    "Quel animal est connu pour son long cou ?",
    ["Lion", "Éléphant", "Girafe", "Gazelle"],
    "Girafe"
)

quiz4 = Quiz(
    "Quel animal est souvent appelé le roi de la jungle ?",
    ["Lion", "Éléphant", "Girafe", "Gazelle"],
    "Lion"
)

quiz5 = Quiz(
    "Quel animal est célèbre pour sa mémoire exceptionnelle ?",
    ["Lion", "Éléphant", "Girafe", "Gazelle"],
    "Éléphant"
)

quiz6 = Quiz(
    "Quel animal est rayé et symbolise la diversité de la faune africaine ?",
    ["Lion", "Éléphant", "Girafe", "Zèbre"],
    "Zèbre"
)

quiz7 = Quiz(
    "Quel animal est connu pour sa rapidité et son agilité dans la savane ?",
    ["Lion", "Éléphant", "Girafe", "Gazelle"],
    "Gazelle"
)

questions = [quiz1, quiz2, quiz3, quiz4, quiz5, quiz6, quiz7]
