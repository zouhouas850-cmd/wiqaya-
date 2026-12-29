"""WIQAYA - P3 : normalisation multilingue.

Le message original n'est jamais modifie : on fabrique des copies simplifiees
qui servent uniquement a la detection.
"""

import re
import unicodedata

# Lettres arabes qui s'ecrivent de plusieurs facons
_ARABE = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي",
                        "ة": "ه", "ؤ": "و", "ئ": "ي", "گ": "ك", "ڭ": "ك",
                        "ـ": None})  # le dernier est le tatweel (etirement)

# Chiffres utilises comme lettres en arabizi
_ARABIZI = {"2": "a", "3": "a", "5": "kh", "7": "h", "8": "h", "9": "q"}


def normaliser(texte):
    """Minuscules, sans accents ni diacritiques, lettres etirees reduites."""
    texte = unicodedata.normalize("NFKC", texte).lower().translate(_ARABE)
    # NFD separe la lettre de son accent ; on retire accents et diacritiques (Mn)
    # et les caracteres invisibles (Cf) qui servent a couper les mots suspects.
    texte = "".join(c for c in unicodedata.normalize("NFD", texte)
                    if unicodedata.category(c) not in ("Mn", "Cf"))
    # 3 lettres identiques ou plus -> 1 seule (les chiffres ne changent pas)
    texte = re.sub(r"([^\W\d_])\1{2,}", r"\1", texte)
    texte = re.sub(r"[^\w\s]|_", " ", texte)  # ponctuation -> espace
    return " ".join(texte.split())


def forme_arabizi(texte):
    """Copie speciale arabizi : 'mosta3jel' -> 'mostaajel' -> 'mostajel'.

    Les chiffres ne sont remplaces que dans les mots qui contiennent aussi des
    lettres : un montant comme 5000 reste intact.
    """
    mots = []
    for mot in normaliser(texte).split():
        if re.search(r"[a-z]", mot) and re.search(r"\d", mot):
            mot = "".join(_ARABIZI.get(c, c) for c in mot)
        mots.append(mot)
    # les lettres doublees sont reduites : 'khalles' == 'khales'
    return re.sub(r"([a-z])\1+", r"\1", " ".join(mots))


def phrases(texte):
    """Decoupe en phrases, pour que les signaux et negations restent locaux."""
    morceaux = re.split(r"[!?؟\n;]+|\.(?=\s|$)", texte)
    return [m for m in morceaux if m.strip()]
