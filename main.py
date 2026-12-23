import sys
from mesa.session import acquire


def main():
    from mesa.ui import App
    if "--smoke-test" in sys.argv:
        import pypdf
        app = App()
        app.withdraw()
        app.update()
        assert len(app.tabs.tabs()) == 3 and app.current()
        app.destroy()
        return
    lock, signal = acquire()
    if not lock:
        return
    app = App()

    def activate():
        if signal.exists():
            signal.unlink(missing_ok=True)
            app.deiconify()
            app.lift()
            app.focus_force()
        app.after(350, activate)

    activate()
    app.mainloop()


if __name__ == "__main__":
    main()
