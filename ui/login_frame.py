import customtkinter as ctk

class LoginFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        self.grid_rowconfigure((0, 5), weight=1)
        self.grid_columnconfigure((0, 2), weight=1)

        self.title_label = ctk.CTkLabel(self, text="Instagram Login", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.grid(row=1, column=1, pady=(0, 20))

        self.username_entry = ctk.CTkEntry(self, placeholder_text="Username", width=250)
        self.username_entry.grid(row=2, column=1, pady=(0, 10))

        self.password_entry = ctk.CTkEntry(self, placeholder_text="Password", show="*", width=250)
        self.password_entry.grid(row=3, column=1, pady=(0, 20))

        self.login_btn = ctk.CTkButton(self, text="Login", command=self.on_login_click, width=250)
        self.login_btn.grid(row=4, column=1, pady=(0, 10))

        self.status_label = ctk.CTkLabel(self, text="", text_color="gray")
        self.status_label.grid(row=5, column=1, sticky="n")

    def on_login_click(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        if not username or not password:
            self.set_status("Please enter both username and password.", "warning")
            return
        self.set_status("Attempting login...")
        self.controller.handle_login(username, password)

    def set_status(self, text, state="info"):
        colors = {"info": "gray", "warning": "orange", "error": "red"}
        self.status_label.configure(text=text, text_color=colors.get(state, "white"))

    def set_state(self, state):
        self.username_entry.configure(state=state)
        self.password_entry.configure(state=state)
        self.login_btn.configure(state=state)

    def clear_inputs(self):
        self.username_entry.delete(0, 'end')
        self.password_entry.delete(0, 'end')

