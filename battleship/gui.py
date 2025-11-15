from __future__ import annotations
import tkinter as tk
from tkinter import messagebox
from tkinter import font as tkfont
from typing import Tuple, Optional, List, Set

from .game import Game
from .board import ShotResult, Board
from .ships import FLEET

Cell = Tuple[int, int]

class BattleshipGUI:
    def __init__(self, root: tk.Tk, size: int = 10, seed: Optional[int] = None):
        self.root = root
        self.root.title("Battleship (Tkinter)")
        self.size = size

        self.game = Game(size=size, seed=seed, auto_place_player=False)

        self.phase = "placement"
        self.orientation = "H"
        self.fleet = list(FLEET)
        self.to_place_index = 0

        self.game.player.ships = []
        self.game.player.shots = {}

        self.font_normal = tkfont.Font(family="Consolas", size=12)
        self.font_sunk   = tkfont.Font(family="Consolas", size=12)
        self.font_sunk.configure(overstrike=1)

        wrapper = tk.Frame(root, padx=8, pady=8)
        wrapper.pack()

        controls = tk.Frame(wrapper)
        controls.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 8))

        self.info_var = tk.StringVar()
        self.info_label = tk.Label(controls, textvariable=self.info_var, font=("Segoe UI", 11, "bold"))
        self.info_label.pack(side="left")

        self.btn_rotate = tk.Button(controls, text="Orientation: Horizontale", command=self.toggle_orientation)
        self.btn_rotate.pack(side="left", padx=8)

        self.btn_reset = tk.Button(controls, text="Réinitialiser", command=self.reset_placement)
        self.btn_reset.pack(side="left")

        self.btn_start = tk.Button(controls, text="Démarrer la partie", state="disabled", command=self.start_game)
        self.btn_start.pack(side="right")

        left = tk.LabelFrame(wrapper, text="Votre grille", padx=6, pady=6)
        right = tk.LabelFrame(wrapper, text="Grille ennemie (vos tirs)", padx=6, pady=6)
        left.grid(row=1, column=0, sticky="nsew", padx=(0, 8))
        right.grid(row=1, column=1, sticky="nsew")

        legend = tk.Label(
            wrapper,
            text="Légende: # = navire, X = touché, X barré = COULÉ, o = à l'eau, . = inconnu"
        )
        legend.grid(row=2, column=0, columnspan=2, pady=(8, 0))

        self.buttons_player: List[List[tk.Button]] = []
        self.buttons_enemy: List[List[tk.Button]] = []

        for r in range(self.size):
            row_btns = []
            for c in range(self.size):
                b = tk.Button(left, width=2, font=self.font_normal, relief="raised",
                              command=lambda rr=r, cc=c: self.on_player_click(rr, cc))
                b.grid(row=r, column=c, padx=1, pady=1)
                row_btns.append(b)
            self.buttons_player.append(row_btns)

        for r in range(self.size):
            row_btns = []
            for c in range(self.size):
                b = tk.Button(
                    right, width=2, font=self.font_normal, relief="raised",
                    command=lambda rr=r, cc=c: self.on_enemy_click(rr, cc)
                )
                b.grid(row=r, column=c, padx=1, pady=1)
                row_btns.append(b)
            self.buttons_enemy.append(row_btns)

        self.update_info()
        self.render_all()

    def toggle_orientation(self):
        self.orientation = "V" if self.orientation == "H" else "H"
        self.btn_rotate.config(text=f"Orientation: {'Verticale' if self.orientation=='V' else 'Horizontale'}")

    def reset_placement(self):
        self.game.player.ships = []
        self.to_place_index = 0
        self.phase = "placement"
        self.btn_start.config(state="disabled")
        self.update_info()
        self.render_all()

    def start_game(self):
        if len(self.game.player.ships) != len(self.fleet):
            return
        self.phase = "play"
        self.update_info()
        self.render_all()

    def update_info(self):
        if self.phase == "placement":
            if self.to_place_index < len(self.fleet):
                spec = self.fleet[self.to_place_index]
                self.info_var.set(f"Placez vos navires — En cours: {spec.name} (taille {spec.size}) | Orientation: {self.orientation}")
            else:
                self.info_var.set("Tous les navires sont placés. Cliquez sur 'Démarrer la partie'.")
        else:
            self.info_var.set("Partie en cours : cliquez sur la grille ennemie pour tirer.")

    def _sunk_cells(self, board: Board) -> Set[Cell]:
        sunk = set()
        for ship in board.ships:
            if ship.is_sunk(board.hits):
                sunk.update(ship.coordinates)
        return sunk

    def _player_has_ship(self, r: int, c: int) -> bool:
        for ship in self.game.player.ships:
            if (r, c) in ship.coordinates:
                return True
        return False

    def _shot_state(self, board: Board, r: int, c: int) -> Optional[bool]:
        return board.shots.get((r, c), None)

    def _style_player_cell(self, btn: tk.Button, r: int, c: int, sunk_cells: Set[Cell]):
        shot = self._shot_state(self.game.player, r, c)
        has_ship = self._player_has_ship(r, c)

        if (r, c) in sunk_cells:
            btn.config(text="X", bg="#c9c9c9", font=self.font_sunk, state="disabled" if self.phase=="play" else "normal")
            return

        if self.phase == "placement":

            if has_ship:
                btn.config(text="#", bg="#e8f5e9", font=self.font_normal, state="normal")
            else:
                btn.config(text=".", bg="#f4f4f4", font=self.font_normal, state="normal")
        else:

            if shot is True:
                btn.config(text="X", bg="#ff9aa2", font=self.font_normal, state="disabled")
            elif shot is False:
                btn.config(text="o", bg="#d6eaff", font=self.font_normal, state="disabled")
            else:
                if has_ship:
                    btn.config(text="#", bg="#e8f5e9", font=self.font_normal, state="disabled")
                else:
                    btn.config(text=".", bg="#f4f4f4", font=self.font_normal, state="disabled")

    def _style_enemy_cell(self, btn: tk.Button, r: int, c: int, sunk_cells: Set[Cell]):
        shot = self._shot_state(self.game.cpu, r, c)

        if self.phase == "placement":

            btn.config(text=".", bg="#f4f4f4", state="disabled", font=self.font_normal)
            return

        if (r, c) in sunk_cells:
            btn.config(text="X", bg="#c9c9c9", state="disabled", font=self.font_sunk)
            return

        if shot is True:
            btn.config(text="X", bg="#ff9aa2", state="disabled", font=self.font_normal)
        elif shot is False:
            btn.config(text="o", bg="#d6eaff", state="disabled", font=self.font_normal)
        else:
            btn.config(text=".", bg="#f4f4f4", state="normal", font=self.font_normal)

    def render_all(self):
        sunk_player = self._sunk_cells(self.game.player)
        sunk_enemy  = self._sunk_cells(self.game.cpu)

        for r in range(self.size):
            for c in range(self.size):
                self._style_player_cell(self.buttons_player[r][c], r, c, sunk_player)
                self._style_enemy_cell(self.buttons_enemy[r][c], r, c, sunk_enemy)

        if self.phase == "placement" and self.to_place_index >= len(self.fleet):
            self.btn_start.config(state="normal")

    def on_player_click(self, r: int, c: int):
        if self.phase != "placement":
            return
        if self.to_place_index >= len(self.fleet):
            return
        spec = self.fleet[self.to_place_index]
        horizontal = (self.orientation == "H")
        if self.game.player.place_ship(spec, (r, c), horizontal):
            self.to_place_index += 1
            self.update_info()
            self.render_all()
        else:
            messagebox.showwarning("Placement impossible", "Le navire sort de la grille ou chevauche un autre.")

    def on_enemy_click(self, r: int, c: int):
        if self.phase != "play":
            return

        res = self.game.fire_player(r, c)
        self.render_all()
        self._toast_result("Vous", res)

        if self.game.cpu.all_sunk():
            self.render_all()
            messagebox.showinfo("Victoire", "Bravo, vous avez gagné !")
            self._disable_enemy_grid()
            return

        before = set(self.game.player.shots.keys())
        cpu_res = self.game.fire_cpu()
        after = set(self.game.player.shots.keys())
        shot_coord = next(iter(after - before)) if len(after) > len(before) else None

        self.render_all()
        if shot_coord:
            (rr, cc) = shot_coord
            self.buttons_player[rr][cc].config(highlightbackground="#333333", highlightthickness=2)
            self.root.after(300, lambda: self.buttons_player[rr][cc].config(highlightthickness=0))

        self._toast_result("IA", cpu_res)

        if self.game.player.all_sunk():
            self.render_all()
            messagebox.showwarning("Défaite", "L'ordinateur a gagné…")
            self._disable_enemy_grid()
            return

    def _disable_enemy_grid(self):
        for r in range(self.size):
            for c in range(self.size):
                self.buttons_enemy[r][c].config(state="disabled")

    def _toast_result(self, who: str, res: ShotResult):
        msg = {
            ShotResult.INVALID: "En dehors du plateau.",
            ShotResult.REPEAT:  "Case déjà visée.",
            ShotResult.MISS:    "À l'eau !",
            ShotResult.HIT:     "Touché !",
            ShotResult.SUNK:    "Coulé !",
        }[res]
        self.root.title(f"Battleship (Tkinter) — {who}: {msg}")

def main():
    root = tk.Tk()
    app = BattleshipGUI(root, size=10, seed=123)
    root.mainloop()

if __name__ == "__main__":
    main()
