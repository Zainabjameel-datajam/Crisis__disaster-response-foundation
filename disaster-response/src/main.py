"""Entry point and integration. Owner: Developer 1."""

import customtkinter as ctk

from src.data import getData


def main() -> None:
    data = getData()  # called once; pass this to the other modules
    ctk.set_appearance_mode("dark")
    app = ctk.CTk()
    app.title("Disaster Response Coordination System")
    app.geometry("900x600")
    summary = (f"Starter foundation: {len(data['nodes'])} locations, "
               f"{len(data['incidents'])} incidents, {len(data['teams'])} teams")
    ctk.CTkLabel(app, text=summary).pack(expand=True)
    app.mainloop()


if __name__ == "__main__":
    main()
