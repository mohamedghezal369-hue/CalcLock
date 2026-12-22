"""Calculatrice et interface Tkinter pour CalcLock."""
from __future__ import annotations

import ast
import operator


_OPERATIONS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def calculer(expression: str) -> float | int:
    """Évalue une expression arithmétique avec une liste blanche AST."""
    try:
        arbre = ast.parse(expression, mode="eval")
    except (SyntaxError, ValueError) as exc:
        raise ValueError("Expression invalide") from exc

    def visiter(noeud: ast.AST) -> float | int:
        if isinstance(noeud, ast.Expression):
            return visiter(noeud.body)
        if isinstance(noeud, ast.Constant) and type(noeud.value) in (int, float):
            return noeud.value
        if isinstance(noeud, ast.BinOp) and type(noeud.op) in _OPERATIONS:
            gauche, droite = visiter(noeud.left), visiter(noeud.right)
            if isinstance(noeud.op, ast.Div) and droite == 0:
                raise ValueError("Division par zéro")
            return _OPERATIONS[type(noeud.op)](gauche, droite)
        if isinstance(noeud, ast.UnaryOp) and type(noeud.op) in _OPERATIONS:
            return _OPERATIONS[type(noeud.op)](visiter(noeud.operand))
        raise ValueError("Expression invalide")

    try:
        return visiter(arbre)
    except (ArithmeticError, RecursionError, OverflowError) as exc:
        raise ValueError("Calcul impossible") from exc


def lancer_interface(lancer_simulation) -> None:
    """Charge Tkinter et lance la fenêtre seulement sur demande graphique."""
    import tkinter as tk
    from tkinter import filedialog, messagebox

    class FenetreCalculatrice(tk.Tk):
        """Fenêtre de calcul et de lancement explicite des simulations."""

        def __init__(self) -> None:
            super().__init__()
            self.title("CalcLock — calculatrice et simulation")
            self.geometry("640x440")
            self.dernier_moteur = None
            self.expression = tk.StringVar()
            tk.Label(self, text="Calculatrice", font=("TkDefaultFont", 16, "bold")).pack(pady=8)
            saisie = tk.Entry(self, textvariable=self.expression, font=("TkDefaultFont", 16), justify="right")
            saisie.pack(fill="x", padx=12)
            saisie.bind("<Return>", lambda _event: self.calculer_expression())
            grille = tk.Frame(self)
            grille.pack(pady=8)
            touches = ("7", "8", "9", "/", "4", "5", "6", "*", "1", "2", "3", "-", "0", ".", "(", ")", "+", "⌫", "C", "=")
            for index, touche in enumerate(touches):
                tk.Button(grille, text=touche, width=6, command=lambda valeur=touche: self.appuyer(valeur)).grid(row=index // 4, column=index % 4, padx=2, pady=2)
            self.resultat = tk.Label(self, text="Résultat : ", anchor="w")
            self.resultat.pack(fill="x", padx=12, pady=4)
            tk.Label(self, text="Simulation éducative : profils et fichiers entièrement fictifs.").pack(pady=4)
            boutons = tk.Frame(self)
            boutons.pack()
            for numero in (1, 2):
                tk.Button(boutons, text=f"Lancer la simulation {numero}", command=lambda n=numero: self._simuler(n)).pack(side="left", padx=5)
            tk.Button(self, text="Exporter le dernier journal en CSV", command=self._exporter).pack(pady=5)

        def appuyer(self, touche: str) -> None:
            """Ajoute une touche ou traite une commande de la calculatrice."""
            if touche == "C":
                self.expression.set("")
            elif touche == "⌫":
                self.expression.set(self.expression.get()[:-1])
            elif touche == "=":
                self.calculer_expression()
            else:
                self.expression.set(self.expression.get() + touche)

        def calculer_expression(self) -> None:
            """Affiche un résultat ou une erreur sans fermer la fenêtre."""
            try:
                self.resultat.config(text=f"Résultat : {calculer(self.expression.get())}")
            except ValueError as exc:
                self.resultat.config(text=f"Erreur : {exc}")

        def _simuler(self, numero: int) -> None:
            try:
                rapport, self.dernier_moteur = lancer_simulation(numero)
                messagebox.showinfo(f"Simulation {numero}", rapport, parent=self)
            except (OSError, ValueError) as exc:
                messagebox.showerror("Erreur de simulation", str(exc), parent=self)

        def _exporter(self) -> None:
            """Enregistre le journal de la dernière simulation choisie."""
            if self.dernier_moteur is None:
                messagebox.showinfo("Journal", "Lancez d'abord une simulation.", parent=self)
                return
            chemin = filedialog.asksaveasfilename(parent=self, title="Exporter le journal", defaultextension=".csv", filetypes=(("Fichier CSV", "*.csv"),), initialfile="journal.csv")
            if chemin:
                self.dernier_moteur.journal.export(chemin)
                messagebox.showinfo("Journal", f"Journal exporté : {chemin}", parent=self)

    FenetreCalculatrice().mainloop()
