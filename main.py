import os, json, webbrowser
from urllib.parse import quote
from kivy.app import App
from kivy.lang import Builder
from kivy.clock import Clock
from kivy.properties import StringProperty
from kivy.core.audio import SoundLoader
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.utils import platform

KV = r"""
<VishpRoot>:
    orientation: "vertical"
    padding: "16dp"
    spacing: "10dp"
    canvas.before:
        Color:
            rgba: .045, .045, .075, 1
        Rectangle:
            pos: self.pos
            size: self.size
    Label:
        text: "[b]VISHP[/b] [color=AE83FF]MUSIC PLAYER[/color]"
        markup: True
        font_size: "23sp"
        size_hint_y: None
        height: "48dp"
    TextInput:
        id: query
        hint_text: "Search song / artist"
        multiline: False
        size_hint_y: None
        height: "48dp"
        on_text_validate: app.search_youtube()
    BoxLayout:
        size_hint_y: None
        height: "46dp"
        spacing: "8dp"
        Button:
            text: "YouTube Music"
            background_normal: ""
            background_color: .78, .12, .18, 1
            on_release: app.search_youtube()
        Button:
            text: "Spotify"
            background_normal: ""
            background_color: .10, .48, .28, 1
            on_release: app.search_spotify()
    Label:
        text: app.message
        size_hint_y: None
        height: "34dp"
        color: .78, .76, .88, 1
    Label:
        text: "MY PHONE MUSIC"
        size_hint_y: None
        height: "28dp"
        color: .72, .60, 1, 1
        halign: "left"
        text_size: self.size
    BoxLayout:
        size_hint_y: None
        height: "46dp"
        spacing: "8dp"
        Button:
            text: "＋ ADD SONG"
            background_normal: ""
            background_color: .40, .22, .85, 1
            on_release: app.add_song()
        Button:
            text: "STOP"
            background_normal: ""
            background_color: .30, .30, .38, 1
            on_release: app.stop_song()
    ScrollView:
        GridLayout:
            id: song_list
            cols: 1
            spacing: "7dp"
            padding: 0, 4
            size_hint_y: None
            height: self.minimum_height
    Label:
        text: "Local audio plays here • Spotify / YouTube use their official players"
        font_size: "11sp"
        color: .55, .53, .65, 1
        size_hint_y: None
        height: "32dp"
"""

class VishpRoot(BoxLayout):
    pass

class VishpMusicPlayer(App):
    message = StringProperty("Add songs from your phone to play them here.")
    sound = None

    def build(self):
        self.title = "VISHP MUSIC PLAYER"
        Builder.load_string(KV)
        self.root_ui = VishpRoot()
        Clock.schedule_once(lambda dt: self.refresh(), 0)
        return self.root_ui

    @property
    def store(self):
        return os.path.join(self.user_data_dir, "my_songs.json")

    def read_songs(self):
        try:
            with open(self.store, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []

    def write_songs(self, songs):
        os.makedirs(self.user_data_dir, exist_ok=True)
        with open(self.store, "w", encoding="utf-8") as f:
            json.dump(songs, f, ensure_ascii=False, indent=2)

    def refresh(self):
        if not hasattr(self, "root_ui"):
            return
        box = self.root_ui.ids.song_list
        box.clear_widgets()
        songs = self.read_songs()
        if not songs:
            box.add_widget(Label(text="No songs added yet.", color=(.75,.73,.82,1),
                                 size_hint_y=None, height="55dp"))
        for song in songs:
            row = BoxLayout(size_hint_y=None, height="54dp", spacing="8dp", padding=("8dp", 0))
            title = Label(text=song["name"], color=(1,1,1,1), halign="left", valign="middle")
            title.bind(size=lambda obj, val: setattr(obj, "text_size", val))
            play = __import__("kivy.uix.button", fromlist=["Button"]).Button(
                text="PLAY", size_hint_x=None, width="82dp",
                background_normal="", background_color=(.40,.22,.85,1))
            play.bind(on_release=lambda btn, p=song["path"]: self.play_song(p))
            row.add_widget(title); row.add_widget(play); box.add_widget(row)

    def add_song(self):
        try:
            from plyer import filechooser
            filechooser.open_file(on_selection=self.selected_file,
                                  filters=["*.mp3", "*.wav", "*.ogg", "*.m4a"])
        except Exception as e:
            self.message = "File picker error: " + str(e)

    def selected_file(self, selection):
        if not selection:
            return
        path = selection[0]
        songs = self.read_songs()
        if not any(x["path"] == path for x in songs):
            songs.append({"name": os.path.splitext(os.path.basename(path))[0], "path": path})
            self.write_songs(songs)
        Clock.schedule_once(lambda dt: self.refresh(), 0)
        self.message = "Song added: " + os.path.basename(path)

    def play_song(self, path):
        try:
            self.stop_song()
            self.sound = SoundLoader.load(path)
            if self.sound:
                self.sound.play()
                self.message = "Playing: " + os.path.basename(path)
            else:
                self.message = "This audio format is not supported by this device."
        except Exception as e:
            self.message = "Playback error: " + str(e)

    def stop_song(self):
        if self.sound:
            self.sound.stop()
            self.sound = None

    def search_youtube(self):
        q = self.root_ui.ids.query.text.strip()
        if q:
            url = "https://music.youtube.com/search?q=" + quote(q)
            webbrowser.open(url)
            self.message = "Opened official YouTube Music search."

    def search_spotify(self):
        q = self.root_ui.ids.query.text.strip()
        if q:
            url = "https://open.spotify.com/search/" + quote(q)
            webbrowser.open(url)
            self.message = "Opened official Spotify search."

if __name__ == "__main__":
    VishpMusicPlayer().run()
