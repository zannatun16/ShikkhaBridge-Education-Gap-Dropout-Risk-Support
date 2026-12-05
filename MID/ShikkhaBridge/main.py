"""ShikkhaBridge - main file. Run:  python main.py"""
import sys


def main():
    try:
        import numpy  # noqa: F401
        import tkinter  # noqa: F401
    except ImportError as err:
        print(f"Missing required module: {err}.\nInstall NumPy with:  pip install numpy")
        sys.exit(1)
    from gui import ShikkhaBridgeApp
    app = ShikkhaBridgeApp()
    app.mainloop()


if __name__ == "__main__":
    main()
