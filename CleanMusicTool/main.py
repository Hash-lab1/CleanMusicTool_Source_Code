import tkinter as tk
from src.ui import CleanMusicToolUI


def main():
    root = tk.Tk()
    app = CleanMusicToolUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
