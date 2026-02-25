import customtkinter as ctk
import threading
from pathlib import Path
from instagram import InstagramClient, TwoFactorRequiredError

from ui.login_frame import LoginFrame
from ui.twofa_frame import TwoFactorFrame
from ui.main_frame import MainScreenFrame

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class InstagramDownloaderApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Instagram Story Downloader")
        self.geometry("600x500")
        
        # Configure grid for frames (1x1)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        self.ig_client = InstagramClient()
        
        # Initialize UI frames
        self.frames = {}
        
        self.frames["Login"] = LoginFrame(self, controller=self)
        self.frames["TwoFactor"] = TwoFactorFrame(self, controller=self)
        self.frames["MainScreen"] = MainScreenFrame(self, controller=self)
        
        for frame in self.frames.values():
            frame.grid(row=0, column=0, sticky="nsew")

        # Initial checks
        self.check_session_and_start()

    def show_frame(self, frame_name):
        frame = self.frames[frame_name]
        frame.tkraise()
        # Notify frame that it is opened if it has an on_show method
        if hasattr(frame, 'on_show'):
            frame.on_show()

    def check_session_and_start(self):
        # We start in a background thread to not freeze the GUI while checking session
        def _check_session():
            success = self.ig_client.load_session()
            if success:
                try:
                    # verify session
                    valid = self.ig_client.verify_session()
                    if valid:
                        self.after(0, self.show_frame, "MainScreen")
                    else:
                        self.after(0, self.ig_client.clear_session)
                        self.after(0, self.frames["Login"].set_state, "normal")
                        self.after(0, self.show_frame, "Login")
                        self.after(0, self.frames["Login"].set_status, "Session expired, please login again.", "warning")
                except Exception as e:
                    self.after(0, self.ig_client.clear_session)
                    self.after(0, self.frames["Login"].set_state, "normal")
                    self.after(0, self.show_frame, "Login")
                    self.after(0, self.frames["Login"].set_status, f"Session error: {e}", "warning")
            else:
                self.after(0, self.frames["Login"].set_state, "normal")
                self.after(0, self.show_frame, "Login")
                self.after(0, self.frames["Login"].set_status, "Please login to continue.", "info")
                
        self.show_frame("Login")
        self.frames["Login"].set_state("disabled")
        self.frames["Login"].set_status("Checking existing session...", "info")
        threading.Thread(target=_check_session, daemon=True).start()

    def handle_login(self, username, password):
        self.frames["Login"].set_status("Logging in...", "info")
        self.frames["Login"].set_state("disabled")
        
        def _do_login():
            try:
                success = self.ig_client.login(username, password)
                if success:
                    self.after(0, self.show_frame, "MainScreen")
            except TwoFactorRequiredError:
                self.after(0, self.frames["Login"].set_status, "2FA required.", "warning")
                self.after(0, self.show_frame, "TwoFactor")
            except Exception as e:
                self.after(0, self.frames["Login"].set_status, f"Login failed: {e}", "error")
            finally:
                self.after(0, self.frames["Login"].set_state, "normal")

        threading.Thread(target=_do_login, daemon=True).start()

    def handle_2fa(self, code):
        self.frames["TwoFactor"].set_status("Verifying 2FA...", "info")
        self.frames["TwoFactor"].set_state("disabled")
        
        def _do_2fa():
            try:
                success = self.ig_client.two_factor_login(code)
                if success:
                    self.after(0, self.show_frame, "MainScreen")
            except Exception as e:
                self.after(0, self.frames["TwoFactor"].set_status, f"2FA failed: {e}", "error")
            finally:
                self.after(0, self.frames["TwoFactor"].set_state, "normal")
                
        threading.Thread(target=_do_2fa, daemon=True).start()

    def handle_logout(self):
        # Run clear_session and UI update in GUI thread.
        # Although network calls are better in background, clear_session is local.
        self.ig_client.clear_session()
        self.frames["Login"].clear_inputs()
        self.frames["TwoFactor"].code_entry.delete(0, 'end')
        self.frames["Login"].set_status("Logged out successfully.", "info")
        self.show_frame("Login")
