import customtkinter as ctk
from customtkinter import filedialog
import threading
from pathlib import Path

DEFAULT_STORIES_DIR = Path(__file__).parent.parent.resolve() / "stories"

class MainScreenFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.current_folder = DEFAULT_STORIES_DIR
        
        # Grid layout for main screen
        self.grid_rowconfigure(4, weight=1) # Log text area row
        self.grid_columnconfigure(0, weight=1)

        # Header bar
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        self.header_frame.grid_columnconfigure(0, weight=1)
        
        self.welcome_label = ctk.CTkLabel(self.header_frame, text="Logged in as: ", font=ctk.CTkFont(size=14, weight="bold"))
        self.welcome_label.grid(row=0, column=0, sticky="w")
        
        self.logout_btn = ctk.CTkButton(self.header_frame, text="Logout", width=80, fg_color="#c0392b", hover_color="#e74c3c", command=self.controller.handle_logout)
        self.logout_btn.grid(row=0, column=1, sticky="e")

        # Target Username
        self.target_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.target_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=10)
        self.target_frame.grid_columnconfigure(0, weight=1)
        
        self.target_username_entry = ctk.CTkEntry(self.target_frame, placeholder_text="Target Username (leave empty for your own stories)")
        self.target_username_entry.grid(row=0, column=0, sticky="ew")

        # Folder selection
        self.folder_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.folder_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=10)
        self.folder_frame.grid_columnconfigure(0, weight=1)
        
        self.folder_path_entry = ctk.CTkEntry(self.folder_frame, placeholder_text="Output folder", state="readonly")
        self.folder_path_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.update_folder_entry()
        
        self.change_folder_btn = ctk.CTkButton(self.folder_frame, text="Change Folder", width=120, command=self.change_folder)
        self.change_folder_btn.grid(row=0, column=1)

        # Download & Progress
        self.download_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.download_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=10)
        self.download_frame.grid_columnconfigure(1, weight=1)

        self.download_btn = ctk.CTkButton(self.download_frame, text="Download Stories", command=self.start_download)
        self.download_btn.grid(row=0, column=0, padx=(0, 10))

        self.progress_bar = ctk.CTkProgressBar(self.download_frame)
        self.progress_bar.grid(row=0, column=1, sticky="ew")
        self.progress_bar.set(0)

        # Log Text Area
        self.log_textbox = ctk.CTkTextbox(self, state="disabled", wrap="word")
        self.log_textbox.grid(row=4, column=0, sticky="nsew", padx=20, pady=(10, 20))

    def on_show(self):
        # Update username when the frame is shown
        username = getattr(self.controller.ig_client, "username", "Unknown")
        self.welcome_label.configure(text=f"Logged in as: {username}")
        # Make sure the default folder is selected visually in entry
        self.update_folder_entry()

    def update_folder_entry(self):
        self.folder_path_entry.configure(state="normal")
        self.folder_path_entry.delete(0, 'end')
        self.folder_path_entry.insert(0, str(self.current_folder))
        self.folder_path_entry.configure(state="readonly")

    def change_folder(self):
        folder_selected = filedialog.askdirectory(initialdir=str(self.current_folder))
        if folder_selected:
            self.current_folder = Path(folder_selected)
            self.update_folder_entry()

    def log_message(self, message):
        self.log_textbox.configure(state="normal")
        self.log_textbox.insert('end', message + "\n")
        self.log_textbox.see('end')
        self.log_textbox.configure(state="disabled")

    def update_progress(self, ratio):
        self.progress_bar.set(ratio)

    def start_download(self):
        # Disable button during download
        self.download_btn.configure(state="disabled")
        self.logout_btn.configure(state="disabled")
        self.change_folder_btn.configure(state="disabled")
        self.target_username_entry.configure(state="disabled")
        self.progress_bar.set(0)
        
        self.log_textbox.configure(state="normal")
        self.log_textbox.delete('1.0', 'end')
        self.log_textbox.configure(state="disabled")
        
        self.log_message(f"Starting download to {self.current_folder}")

        def _do_download():
            target_uname = self.target_username_entry.get().strip()
            try:
                # Thread-safe callbacks
                def pg_callback(ratio):
                    self.after(0, self.update_progress, ratio)
                
                def lg_callback(msg):
                    self.after(0, self.log_message, msg)
                    
                downloaded_ct = self.controller.ig_client.download_stories(
                    folder=self.current_folder, 
                    progress_callback=pg_callback, 
                    log_callback=lg_callback,
                    target_username=target_uname if target_uname else None
                )
                
                self.after(0, self.log_message, f"Success! Total downloaded files: {downloaded_ct}")
                if downloaded_ct > 0:
                    self.after(0, self.log_message, f"Saved in: {self.current_folder}")

            except Exception as e:
                self.after(0, self.log_message, f"Error: {e}")
            finally:
                # Re-enable UI components via 'normal'
                self.after(0, self.download_btn.configure, {"state": "normal"})
                self.after(0, self.logout_btn.configure, {"state": "normal"})
                self.after(0, self.change_folder_btn.configure, {"state": "normal"})
                self.after(0, self.target_username_entry.configure, {"state": "normal"})

        threading.Thread(target=_do_download, daemon=True).start()
