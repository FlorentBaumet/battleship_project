import os, sys
import pytest

if sys.platform != "win32" and not os.environ.get("DISPLAY"):
    pytest.skip("No DISPLAY for Tkinter GUI tests", allow_module_level=True)

tk = pytest.importorskip("tkinter")

def test_gui_starts_and_clicks():
    from battleship.gui import BattleshipGUI
    root = tk.Tk()
    root.withdraw()
    try:
        app = BattleshipGUI(root, size=6, seed=123)
        app.on_enemy_click(0, 0)
    finally:
        root.destroy()
