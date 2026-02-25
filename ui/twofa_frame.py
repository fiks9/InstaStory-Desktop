import customtkinter as ctk

class TwoFactorFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        self.grid_rowconfigure((0, 4), weight=1)
        self.grid_columnconfigure((0, 2), weight=1)

        self.title_label = ctk.CTkLabel(self, text="Two-Factor Authentication", font=ctk.CTkFont(size=20, weight="bold"))
        self.title_label.grid(row=1, column=1, pady=(0, 20))

        self.code_entry = ctk.CTkEntry(self, placeholder_text="6-digit code", width=250)
        self.code_entry.grid(row=2, column=1, pady=(0, 20))

        self.confirm_btn = ctk.CTkButton(self, text="Confirm", command=self.on_confirm_click, width=250)
        self.confirm_btn.grid(row=3, column=1, pady=(0, 10))

        self.status_label = ctk.CTkLabel(self, text="", text_color="gray")
        self.status_label.grid(row=4, column=1, sticky="n")

    def on_confirm_click(self):
        code = self.code_entry.get().strip()
        if not code:
            self.set_status("Please enter the code.", "warning")
            return
        self.controller.handle_2fa(code)

    def set_status(self, text, state="info"):
        colors = {"info": "gray", "warning": "orange", "error": "red"}
        self.status_label.configure(text=text, text_color=colors.get(state, "white"))

    def set_state(self, state):
        self.code_entry.configure(state=state)
        self.confirm_btn.configure(state=state)

