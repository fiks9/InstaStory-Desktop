import os
import json
from pathlib import Path
from instagrapi import Client
from instagrapi.exceptions import TwoFactorRequired, BadPassword, ChallengeRequired

class TwoFactorRequiredError(Exception):
    pass

class InstagramClient:
    def __init__(self):
        self.client = Client()
        self.session_file = Path(__file__).parent / "session.json"
        
        # Configure client behaviour to mimic typical usage apps
        self.client.delay_range = [1, 3]

    @property
    def username(self):
        return self.client.username or "Unknown"

    def load_session(self):
        if self.session_file.exists():
            try:
                # Load existing session configuration
                self.client.load_settings(self.session_file)
                # Ensure username is parsed from settings back into client if it's not preset
                with open(self.session_file, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                if "authorization_data" in settings and "ds_user" in settings["authorization_data"]:
                    self.client.username = settings["authorization_data"]["ds_user"]
                return True
            except Exception as e:
                print(f"Failed to load session: {e}")
        return False

    def verify_session(self):
        # Return True if session is valid by trying to fetch the timeline.
        try:
            self.client.get_timeline_feed()
            if not self.client.username or self.client.username == "Unknown":
                try:
                    self.client.username = self.client.account_info().username
                except Exception:
                    pass
            return True
        except Exception:
            return False

    def login(self, username, password):
        self.client.username = username
        self.client.password = password
        try:
            result = self.client.login(username, password)
            if result:
                # Save session 
                self.client.dump_settings(self.session_file)
            return result
        except TwoFactorRequired:
            raise TwoFactorRequiredError("2FA Required")
        except BadPassword:
            raise Exception("Bad password or incorrect username.")
        except ChallengeRequired:
            raise Exception("Challenge required. Please approve the login on your phone or regular browser.")
        except Exception as e:
            raise Exception(str(e))

    def two_factor_login(self, code):
        try:
            result = self.client.two_factor_login(code)
            if result:
                self.client.dump_settings(self.session_file)
            return result
        except Exception as e:
            raise Exception(str(e))

    def clear_session(self):
        if self.session_file.exists():
            os.remove(self.session_file)
        self.client = Client()  # Re-initialize to clear state

    def download_stories(self, folder, progress_callback, log_callback, target_username=None):
        try:
            folder_path = Path(folder)
            if not folder_path.exists():
                folder_path.mkdir(parents=True, exist_ok=True)
            
            if target_username:
                log_callback(f"Fetching user ID for '{target_username}'...")
                user_id = self.client.user_id_from_username(target_username)
            else:
                log_callback("Fetching user ID...")
                user_id = self.client.user_id
            
            log_callback("Fetching story items...")
            stories = self.client.user_stories(user_id)
            
            total_stories = len(stories)
            if total_stories == 0:
                log_callback("No stories found.")
                progress_callback(1.0)
                return 0

            log_callback(f"Found {total_stories} stories. Starting download...")
            
            downloaded = 0
            for i, story in enumerate(stories):
                try:
                    log_callback(f"Downloading story {i+1}/{total_stories} ...")
                    # instagrapi story_download accepts the PK and downloads video or picture automatically
                    self.client.story_download(story.pk, folder=folder_path)
                    downloaded += 1
                except Exception as e:
                    log_callback(f"Error downloading story {story.pk}: {e}")
                
                # Update progress sequentially
                progress_callback((i + 1) / total_stories)
                
            return downloaded

        except Exception as e:
            raise Exception(f"Failed during download: {str(e)}")
