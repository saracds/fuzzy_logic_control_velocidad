import tkinter as tk
from gui.main_window import FuzzyControlGUI

def main():
    root = tk.Tk()
    app = FuzzyControlGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
