import io
import os
import pygame
import customtkinter as ctk
from tkinter import filedialog
from PIL import Image, ImageDraw
from CTkListbox import CTkListbox

class MusicPlayer:
    def __init__(self, root):
        self.root = root
        self.root.title("Music Player")
        self.root.geometry("1080x720")
        self.root.minsize(960, 640)
        self.base_path = os.path.dirname(os.path.abspath(__file__))

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        self.root.configure(fg_color="#000000")

        pygame.mixer.init()

        self.playlist = []
        self.current_index = None
        self.current_song = None
        self.song_length = 0
        self.history = []

        self.app_logo = self.load_image(os.path.join(self.base_path, "assets", "logo.png"), (42, 42))
        self.play_icon = self.load_icon("play_arrow_24dp_E3E3E3_FILL1_wght400_GRAD0_opsz24.svg")
        self.stop_icon = self.load_icon("pause_24dp_E3E3E3_FILL1_wght400_GRAD0_opsz24.svg")
        self.next_icon = self.load_icon("skip_next_24dp_E3E3E3_FILL1_wght400_GRAD0_opsz24.svg")
        self.prev_icon = self.load_icon("skip_previous_24dp_E3E3E3_FILL1_wght400_GRAD0_opsz24.svg")

        self.top_frame = ctk.CTkFrame(self.root, height=80, corner_radius=0, fg_color="#000000")
        self.top_frame.pack(side="top", fill="x", padx=0, pady=0)

        self.app_logo_label = ctk.CTkLabel(
            self.top_frame,
            text=" Music Player",
            image=self.app_logo,
            compound="left",
            font=ctk.CTkFont(size=22, weight="bold"),
            anchor="w"
        )
        self.app_logo_label.pack(side="left", padx=20, pady=20)

        self.lbl_now_playing = ctk.CTkLabel(
            self.top_frame,
            text="Tidak ada lagu yang diputar",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#ffc500",
            anchor="e"
        )
        self.lbl_now_playing.pack(side="right", padx=20, pady=20)

        self.sidebar_frame = ctk.CTkFrame(self.root, width=260, corner_radius=0, fg_color="#000000")
        self.sidebar_frame.pack(side="left", fill="y", padx=0, pady=0)

        self.logo_label = ctk.CTkLabel(
            self.sidebar_frame,
            text="Music Player",
            font=ctk.CTkFont(size=22, weight="bold"),
            fg_color="#000000",
            text_color="#ffc500",
            anchor="w"
        )
        self.logo_label.pack(padx=20, pady=(20, 10), anchor="w")

        self.btn_browse = ctk.CTkButton(
            self.sidebar_frame,
            text="Browse Music Folder",
            command=self.browse_folder,
            fg_color="#ffc500",
            hover_color="#e5b300",
            text_color="#000000",
            corner_radius=16,
            height=40
        )
        self.btn_browse.pack(padx=20, pady=10, fill="x")

        self.last_played_frame = ctk.CTkFrame(self.sidebar_frame, corner_radius=0, fg_color="#000000")
        self.last_played_frame.pack(padx=20, pady=20, fill="x", expand=False)

        self.last_played_title = ctk.CTkLabel(
            self.last_played_frame,
            text="Riwayat Putar",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.last_played_title.pack(padx=16, pady=(16, 8), anchor="w")

        self.history_box = ctk.CTkTextbox(
            self.last_played_frame,
            width=220,
            height=260,
            font=ctk.CTkFont(size=14),
            corner_radius=16
        )
        self.history_box.pack(padx=16, pady=(0, 16), fill="both", expand=True)
        self.history_box.insert("0.0", "Belum ada lagu diputar")
        self.history_box.configure(state="disabled")

        self.main_frame = ctk.CTkFrame(self.root, fg_color="#000000")
        self.main_frame.pack(side="right", fill="both", expand=True, padx=(0, 0), pady=(0, 0))

        self.content_frame = ctk.CTkFrame(self.main_frame, corner_radius=0, fg_color="#1a1200")
        self.content_frame.pack(fill="both", expand=True)

        self.lbl_main_title = ctk.CTkLabel(
            self.content_frame,
            text="Daftar Lagu",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.lbl_main_title.pack(padx=20, pady=(20, 10), anchor="w")

        self.playlist_box = CTkListbox(
            self.content_frame,
            width=700,
            height=340,
            fg_color="#000000",
            corner_radius=16,
            border_width=0
        )
        self.playlist_box.pack(padx=20, pady=(0, 20), fill="both", expand=True)

        self.control_frame = ctk.CTkFrame(self.content_frame, corner_radius=16, fg_color="#000000")
        self.control_frame.pack(fill="x", padx=20, pady=(0, 10))

        self.btn_prev = ctk.CTkButton(
            self.control_frame,
            text="" if self.prev_icon else "⏮",
            image=self.prev_icon,
            width=54,
            height=54,
            corner_radius=18,
            fg_color="#000000",
            hover_color="#1a1200",
            command=self.previous_song
        )
        self.btn_prev.pack(side="left", padx=(20, 10), pady=16)

        self.btn_play = ctk.CTkButton(
            self.control_frame,
            text="" if self.play_icon else "▶",
            image=self.play_icon,
            width=54,
            height=54,
            corner_radius=18,
            fg_color="#ffc500",
            hover_color="#e5b300",
            text_color="#000000",
            command=self.play_song
        )
        self.btn_play.pack(side="left", padx=10, pady=16)

        self.btn_stop = ctk.CTkButton(
            self.control_frame,
            text="" if self.stop_icon else "⏹",
            image=self.stop_icon,
            width=54,
            height=54,
            corner_radius=18,
            fg_color="#000000",
            hover_color="#1a1200",
            command=self.stop_music
        )
        self.btn_stop.pack(side="left", padx=10, pady=16)

        self.btn_next = ctk.CTkButton(
            self.control_frame,
            text="" if self.next_icon else "⏭",
            image=self.next_icon,
            width=54,
            height=54,
            corner_radius=18,
            fg_color="#000000",
            hover_color="#1a1200",
            command=self.next_song
        )
        self.btn_next.pack(side="left", padx=10, pady=16)

        self.progress_frame = ctk.CTkFrame(self.content_frame, corner_radius=16, fg_color="#000000")
        self.progress_frame.pack(fill="x", padx=20, pady=(0, 20))

        self.song_progress = ctk.CTkProgressBar(self.progress_frame, width=1.0)
        self.song_progress.set(0)
        self.song_progress.pack(fill="x", padx=20, pady=(20, 4))
        self.song_progress.bind("<Button-1>", self.on_progress_click)
        self.song_progress.bind("<B1-Motion>", self.on_progress_click)
        self.song_progress.bind("<ButtonRelease-1>", self.on_progress_click)

        self.lbl_progress = ctk.CTkLabel(
            self.progress_frame,
            text="00:00 / 00:00",
            font=ctk.CTkFont(size=14),
            anchor="e"
        )
        self.lbl_progress.pack(padx=20, pady=(0, 20), anchor="e")

        self.root.after(1000, self.update_progress)

    def load_image(self, path, size):
        try:
            if path.lower().endswith(".svg"):
                from cairosvg import svg2png
                png_data = svg2png(url=path, output_width=size[0], output_height=size[1])
                image = Image.open(io.BytesIO(png_data)).convert("RGBA")
            else:
                image = Image.open(path).convert("RGBA")
            image = image.resize(size, Image.LANCZOS)
            return ctk.CTkImage(light_image=image, dark_image=image, size=size)
        except Exception:
            return None

    def load_icon(self, filename, size=(28, 28)):
        icon_path = os.path.join(self.base_path, "assets", "icon", filename)
        if not os.path.exists(icon_path):
            return None
        try:
            from cairosvg import svg2png
            png_data = svg2png(url=icon_path, output_width=size[0], output_height=size[1])
            image = Image.open(io.BytesIO(png_data)).convert("RGBA")
            return ctk.CTkImage(light_image=image, dark_image=image, size=size)
        except Exception:
            try:
                image = Image.open(icon_path).convert("RGBA")
                image = image.resize(size, Image.LANCZOS)
                return ctk.CTkImage(light_image=image, dark_image=image, size=size)
            except Exception:
                return None

    def browse_folder(self):
        folder_selected = filedialog.askdirectory()
        if folder_selected:
            self.playlist.clear()
            self.playlist_box.delete(0, "end")
            self.current_index = None
            self.current_song = None
            self.lbl_now_playing.configure(text="Pilih lagu untuk diputar")
            self.lbl_progress.configure(text="00:00 / 00:00")
            self.song_progress.set(0)

            for file in sorted(os.listdir(folder_selected)):
                if file.lower().endswith((".mp3", ".wav", ".ogg")):
                    self.playlist.append(os.path.join(folder_selected, file))
                    self.playlist_box.insert("end", file)

    def selected_playlist_index(self):
        selected = self.playlist_box.curselection()
        if selected and len(selected) > 0:
            return selected[0]
        return None

    def play_song(self):
        selected_index = self.selected_playlist_index()
        if selected_index is None:
            if self.current_index is not None:
                selected_index = self.current_index
            elif self.playlist:
                selected_index = 0
            else:
                return

        self.set_song(selected_index)

    def set_song(self, index):
        if index < 0 or index >= len(self.playlist):
            return

        self.current_index = index
        self.current_song = self.playlist[index]
        song_name = os.path.basename(self.current_song)

        try:
            pygame.mixer.music.load(self.current_song)
            pygame.mixer.music.play()
        except Exception:
            self.lbl_now_playing.configure(text="Gagal memutar lagu")
            return

        self.song_length = self.get_song_length(self.current_song)
        self.lbl_now_playing.configure(text=f"Now Playing: {song_name}")
        self.update_last_played_display(song_name)
        self.song_progress.set(0)
        self.lbl_progress.configure(text=f"00:00 / {self.format_time(self.song_length)}")

    def stop_music(self):
        pygame.mixer.music.stop()
        self.lbl_now_playing.configure(text="Playback stopped")
        self.song_progress.set(0)
        self.lbl_progress.configure(text="00:00 / 00:00")

    def previous_song(self):
        if not self.playlist:
            return
        if self.current_index is None:
            self.current_index = 0
        self.current_index = (self.current_index - 1) % len(self.playlist)
        self.set_song(self.current_index)

    def next_song(self):
        if not self.playlist:
            return
        if self.current_index is None:
            self.current_index = -1
        self.current_index = (self.current_index + 1) % len(self.playlist)
        self.set_song(self.current_index)

    def update_last_played_display(self, song_name):
        self.history.insert(0, song_name)
        if len(self.history) > 10:
            self.history.pop()
        self.refresh_history_box()

    def refresh_history_box(self):
        self.history_box.configure(state="normal")
        self.history_box.delete("0.0", "end")
        if self.history:
            self.history_box.insert("0.0", "\n".join(self.history))
        else:
            self.history_box.insert("0.0", "Belum ada lagu diputar")
        self.history_box.configure(state="disabled")

    def find_song_thumbnail(self, song_path):
        if not song_path:
            return None
        base_dir, filename = os.path.split(song_path)
        base_name, _ = os.path.splitext(filename)
        for ext in (".png", ".jpg", ".jpeg", ".webp"):
            candidate = os.path.join(base_dir, f"{base_name}{ext}")
            if os.path.exists(candidate):
                return self.load_image(candidate, (180, 180))
        return None

    def get_song_length(self, song_path):
        try:
            sound = pygame.mixer.Sound(song_path)
            length = sound.get_length()
            sound.stop()
            return int(length)
        except Exception:
            return 0

    def format_time(self, seconds):
        minutes = int(seconds) // 60
        secs = int(seconds) % 60
        return f"{minutes:02}:{secs:02}"

    def on_progress_click(self, event):
        if not self.current_song or self.song_length == 0:
            return
        widget = event.widget
        width = widget.winfo_width()
        if width <= 0:
            return
        x = event.x
        progress = min(max(x / width, 0.0), 1.0)
        seek_time = int(progress * self.song_length)
        self.seek_song(seek_time)

    def seek_song(self, position_seconds):
        try:
            pygame.mixer.music.play(start=position_seconds)
            self.lbl_progress.configure(text=f"{self.format_time(position_seconds)} / {self.format_time(self.song_length)}")
            self.song_progress.set(min(position_seconds / self.song_length, 1.0))
        except Exception:
            pass

    def update_progress(self):
        if self.current_song and pygame.mixer.music.get_busy():
            current_time = pygame.mixer.music.get_pos() / 1000.0
            duration = self.song_length or self.get_song_length(self.current_song)
            if duration > 0:
                progress = min(current_time / duration, 1.0)
                self.song_progress.set(progress)
                self.lbl_progress.configure(text=f"{self.format_time(current_time)} / {self.format_time(duration)}")
            else:
                self.lbl_progress.configure(text=f"{self.format_time(current_time)} / 00:00")
        self.root.after(1000, self.update_progress)

if __name__ == "__main__":
    root = ctk.CTk()
    app = MusicPlayer(root)
    app.root.mainloop()
