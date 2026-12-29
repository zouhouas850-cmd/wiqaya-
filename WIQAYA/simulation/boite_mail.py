"""Boîte mail fictive."""


class BoiteMail:
    def __init__(self):
        self.messages = []

    def recevoir(self, texte, externe=True):
        """externe=True : le message vient de l'extérieur de l'entreprise."""
        self.messages.append({"texte": texte, "externe": externe})
