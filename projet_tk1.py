import random
import tkinter as tk
from tkinter import messagebox

# Configuration des cartes
VALEURS = {
    '2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7, '8': 8, '9': 9, '10': 10,
    'Valet': 11, 'Dame': 12, 'Roi': 13, 'As': 14
}
ENSEMBLES = ['♠', '♥', '♦', '♣']
COULEURS_ENSEIGNES = {'♠': '#1E293B', '♣': '#1E293B', '♥': '#E11D48', '♦': '#E11D48'}

class Carte:
    def __init__(self, valeur, enseigne):
        self.valeur = valeur
        self.enseigne = enseigne
        self.force = VALEURS[valeur]

    def __str__(self):
        val_short = {'Valet': 'J', 'Dame': 'Q', 'Roi': 'K', 'As': 'A'}.get(self.valeur, self.valeur)
        return f"{val_short}{self.enseigne}"


class CarteWidget(tk.Frame):
    """ Composant graphique représentant une vraie carte de jeu """
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg="#10B981", width=120, height=170, highlightbackground="#059669", highlightthickness=2, **kwargs)
        self.pack_propagate(False)
        
        # Structure de la carte (Fond blanc)
        self.inner = tk.Frame(self, bg="#FFFFFF")
        self.inner.pack(fill="both", expand=True, padx=4, pady=4)
        
        # Coins de la carte
        self.lbl_top = tk.Label(self.inner, text="", font=("Segoe UI", 11, "bold"), bg="#FFFFFF", anchor="w")
        self.lbl_top.pack(fill="x", padx=6, pady=(4, 0))

        # Centre de la carte
        self.lbl_center = tk.Label(self.inner, text="🂠", font=("Segoe UI", 36), bg="#FFFFFF")
        self.lbl_center.pack(expand=True)

        self.lbl_bottom = tk.Label(self.inner, text="", font=("Segoe UI", 11, "bold"), bg="#FFFFFF", anchor="e")
        self.lbl_bottom.pack(fill="x", padx=6, pady=(0, 4))

        self.afficher_dos()

    def afficher_dos(self):
        self.inner.configure(bg="#1E293B")
        self.lbl_top.configure(text="", bg="#1E293B")
        self.lbl_bottom.configure(text="", bg="#1E293B")
        self.lbl_center.configure(text="🂠", fg="#94A3B8", bg="#1E293B", font=("Segoe UI", 40))

    def afficher_carte(self, carte: Carte):
        col = COULEURS_ENSEIGNES[carte.enseigne]
        val_display = {'Valet': 'J', 'Dame': 'Q', 'Roi': 'K', 'As': 'A'}.get(carte.valeur, carte.valeur)
        
        self.inner.configure(bg="#FFFFFF")
        self.lbl_top.configure(text=f"{val_display}{carte.enseigne}", fg=col, bg="#FFFFFF")
        self.lbl_bottom.configure(text=f"{val_display}{carte.enseigne}", fg=col, bg="#FFFFFF")
        self.lbl_center.configure(text=carte.enseigne, fg=col, bg="#FFFFFF", font=("Segoe UI", 38))


class JeuDeBatailleModerne(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Jeu de la Bataille carte")
        self.geometry("750x620")
        self.configure(bg="#0F172A")

        self.paquet = []
        self.deck_joueur = []
        self.deck_orxi = []
        self.en_simulation = False

        self.creer_interface()
        self.initialiser_partie()

    def creer_interface(self):
        # En-tête
        header = tk.Frame(self, bg="#0F172A")
        header.pack(fill="x", pady=15)

        tk.Label(
            header, 
            text="Bataille de carte", 
            font=("Segoe UI", 24, "bold"), 
            bg="#0F172A", 
            fg="#F8FAFC"
        ).pack()

        # Tapis de Jeu (Style Vert Feutre Casino)
        self.tapis = tk.Frame(self, bg="#065F46", bd=0, highlightbackground="#047857", highlightthickness=3)
        self.tapis.pack(pady=5, fill="both", expand=True, padx=25)

        self.tapis.columnconfigure(0, weight=1)
        self.tapis.columnconfigure(1, weight=1)

        # --- Joueur 1 ---
        frame_j1 = tk.Frame(self.tapis, bg="#065F46")
        frame_j1.grid(row=0, column=0, pady=15)

        tk.Label(frame_j1, text="JOUEUR 1", font=("Segoe UI", 12, "bold"), bg="#065F46", fg="#A7F3D0").pack()
        self.badge_j1 = tk.Label(frame_j1, text="26 cartes", font=("Segoe UI", 10), bg="#047857", fg="#FFFFFF", padx=10, pady=2)
        self.badge_j1.pack(pady=5)

        self.widget_card_j1 = CarteWidget(self.tapis)
        self.widget_card_j1.grid(row=1, column=0, pady=10)

        # --- Ordinateur ---
        frame_j2 = tk.Frame(self.tapis, bg="#065F46")
        frame_j2.grid(row=0, column=1, pady=15)

        tk.Label(frame_j2, text="ORDINATEUR", font=("Segoe UI", 12, "bold"), bg="#065F46", fg="#FCA5A5").pack()
        self.badge_j2 = tk.Label(frame_j2, text="26 cartes", font=("Segoe UI", 10), bg="#B91C1C", fg="#FFFFFF", padx=10, pady=2)
        self.badge_j2.pack(pady=5)

        self.widget_card_j2 = CarteWidget(self.tapis)
        self.widget_card_j2.grid(row=1, column=1, pady=10)

        # Statut du Tour
        self.lbl_statut = tk.Label(
            self, 
            text="Prêt à lancer le jeu !", 
            font=("Segoe UI", 12, "bold"), 
            bg="#0F172A", 
            fg="#38BDF8"
        )
        self.lbl_statut.pack(pady=10)

        # Journal / Historique des Pli
        self.txt_log = tk.Text(self, height=3, bg="#1E293B", fg="#94A3B8", font=("Consolas", 9), bd=0, highlightthickness=0)
        self.txt_log.pack(fill="x", padx=25, pady=(0, 10))

        # Barre de boutons
        frame_controls = tk.Frame(self, bg="#0F172A")
        frame_controls.pack(pady=(0, 15))

        self.btn_next = tk.Button(
            frame_controls, text="Tour Suivant ➔", font=("Segoe UI", 11, "bold"),
            bg="#2563EB", fg="white", activebackground="#1D4ED8", activeforeground="white",
            bd=0, padx=15, pady=8, cursor="hand2", command=self.jouer_tour
        )
        self.btn_next.grid(row=0, column=0, padx=8)

        self.btn_sim = tk.Button(
            frame_controls, text="▶ Simulation Auto", font=("Segoe UI", 11, "bold"),
            bg="#059669", fg="white", activebackground="#047857", activeforeground="white",
            bd=0, padx=15, pady=8, cursor="hand2", command=self.toggle_simulation
        )
        self.btn_sim.grid(row=0, column=1, padx=8)

        self.btn_reset = tk.Button(
            frame_controls, text="🔄 Réinitialiser", font=("Segoe UI", 11),
            bg="#475569", fg="white", activebackground="#334155", activeforeground="white",
            bd=0, padx=15, pady=8, cursor="hand2", command=self.initialiser_partie
        )
        self.btn_reset.grid(row=0, column=2, padx=8)

    def log(self, text):
        self.txt_log.insert("1.0", text + "\n")
        self.txt_log.see("1.0")

    def initialiser_partie(self):
        self.en_simulation = False
        self.btn_sim.configure(text="▶ Simulation Auto", bg="#059669")

        self.paquet = [Carte(v, e) for v in VALEURS.keys() for e in ENSEMBLES]
        random.shuffle(self.paquet)

        self.deck_joueur = self.paquet[:26]
        self.deck_orxi = self.paquet[26:]

        self.widget_card_j1.afficher_dos()
        self.widget_card_j2.afficher_dos()
        
        self.txt_log.delete("1.0", tk.END)
        self.log("--- Nouvelle partie démarrée ---")
        self.mettre_a_jour_affichage("Cliquez sur 'Tour Suivant' ou lancez l'Auto-Simulation.")

    def mettre_a_jour_affichage(self, message=""):
        self.badge_j1.configure(text=f"{len(self.deck_joueur)} cartes")
        self.badge_j2.configure(text=f"{len(self.deck_orxi)} cartes")
        if message:
            self.lbl_statut.configure(text=message)

    def jouer_tour(self, tapis=None):
        if not self.deck_joueur or not self.deck_orxi:
            self.fin_de_partie()
            return

        if tapis is None:
            tapis = []

        c1 = self.deck_joueur.pop(0)
        c2 = self.deck_orxi.pop(0)
        tapis.extend([c1, c2])

        self.widget_card_j1.afficher_carte(c1)
        self.widget_card_j2.afficher_carte(c2)

        if c1.force > c2.force:
            self.deck_joueur.extend(tapis)
            msg = f"Joueur 1 remporte le pli ({c1} vs {c2})"
            self.mettre_a_jour_affichage(msg)
            self.log(f"🟢 J1 gagne: {c1} > {c2}")
        elif c2.force > c1.force:
            self.deck_orxi.extend(tapis)
            msg = f"L'Ordinateur remporte le pli ({c2} vs {c1})"
            self.mettre_a_jour_affichage(msg)
            self.log(f"🔴 Ordi gagne: {c2} > {c1}")
        else:
            msg = f"⚡ BATAILLE ! ({c1} = {c2})"
            self.lbl_statut.configure(text=msg, fg="#F59E0B")
            self.log(f"⚡ BATAILLE déclenchée ({c1} = {c2})")

            if len(self.deck_joueur) < 2 or len(self.deck_orxi) < 2:
                self.fin_de_partie()
                return

            tapis.append(self.deck_joueur.pop(0))
            tapis.append(self.deck_orxi.pop(0))
            
            self.after(600, lambda: self.jouer_tour(tapis))
            return

        if self.en_simulation and self.deck_joueur and self.deck_orxi:
            self.after(100, self.jouer_tour)

    def toggle_simulation(self):
        if self.en_simulation:
            self.en_simulation = False
            self.btn_sim.configure(text="▶ Simulation Auto", bg="#059669")
        else:
            self.en_simulation = True
            self.btn_sim.configure(text="⏸ Pause", bg="#D97706")
            self.jouer_tour()

    def fin_de_partie(self):
        self.en_simulation = False
        self.btn_sim.configure(text="▶ Simulation Auto", bg="#059669")

        if len(self.deck_joueur) > len(self.deck_orxi):
            gagnant = "🏆 Victoire éclatante du Joueur 1 !"
        elif len(self.deck_orxi) > len(self.deck_joueur):
            gagnant = "🤖 L'Ordinateur a remporté la partie !"
        else:
            gagnant = "🤝 Égalité parfaite !"

        self.lbl_statut.configure(text=f"FIN : {gagnant}", fg="#F59E0B")
        messagebox.showinfo("Fin de Partie", gagnant)

if __name__ == "__main__":
    app = JeuDeBatailleModerne()
    app.mainloop()