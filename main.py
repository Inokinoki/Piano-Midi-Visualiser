from threading import Thread
import os
from key import *
from piano import Piano
import pygame as pg
from mido import MidiFile
from keymap import midi_number_to_note
import sys
from piano_roll import PianoRoll


class SongSelector:
    """Song selection menu GUI."""
    
    def __init__(self, display: pg.surface.Surface):
        self.display = display
        self.songs = self.load_songs()
        self.selected_index = 0
        self.scroll_offset = 0
        self.max_visible = 12
        self.font_large = pg.font.Font(None, 48)
        self.font_medium = pg.font.Font(None, 32)
        self.font_small = pg.font.Font(None, 24)
        
    def load_songs(self) -> list[str]:
        """Load available MIDI files from songs directory."""
        songs_dir = 'songs'
        if not os.path.exists(songs_dir):
            return []
        
        songs = []
        for file in sorted(os.listdir(songs_dir)):
            if file.lower().endswith(('.mid', '.midi')):
                songs.append(os.path.join(songs_dir, file))
        return songs
    
    def get_display_name(self, path: str) -> str:
        """Get a clean display name from file path."""
        name = os.path.basename(path)
        # Remove extension
        name = os.path.splitext(name)[0]
        # Replace common separators with spaces
        name = name.replace('-', ' ').replace('_', ' ')
        return name
    
    def draw(self):
        """Draw the song selection menu."""
        self.display.fill((25, 25, 30))
        
        # Draw title
        title = self.font_large.render("🎹 Piano MIDI Visualizer", True, (255, 255, 255))
        self.display.blit(title, (self.display.get_width() // 2 - title.get_width() // 2, 30))
        
        # Draw subtitle
        subtitle = self.font_small.render("Select a song to play", True, (150, 150, 150))
        self.display.blit(subtitle, (self.display.get_width() // 2 - subtitle.get_width() // 2, 80))
        
        # Draw song list
        list_start_y = 120
        item_height = 40
        
        if not self.songs:
            no_songs = self.font_medium.render("No MIDI files found in 'songs' folder", True, (200, 100, 100))
            self.display.blit(no_songs, (self.display.get_width() // 2 - no_songs.get_width() // 2, 250))
            return
        
        # Draw visible songs
        visible_songs = self.songs[self.scroll_offset:self.scroll_offset + self.max_visible]
        
        for i, song_path in enumerate(visible_songs):
            actual_index = self.scroll_offset + i
            y = list_start_y + i * item_height
            
            # Highlight selected item
            if actual_index == self.selected_index:
                pg.draw.rect(self.display, (60, 60, 80), (50, y - 5, self.display.get_width() - 100, item_height - 5), border_radius=8)
                pg.draw.rect(self.display, (100, 100, 150), (50, y - 5, self.display.get_width() - 100, item_height - 5), width=2, border_radius=8)
                color = (255, 255, 255)
                # Draw selection indicator
                indicator = self.font_medium.render("▶", True, (100, 200, 255))
                self.display.blit(indicator, (60, y))
            else:
                color = (180, 180, 180)
            
            # Draw song name
            display_name = self.get_display_name(song_path)
            # Truncate if too long
            if len(display_name) > 60:
                display_name = display_name[:57] + "..."
            
            song_text = self.font_medium.render(display_name, True, color)
            self.display.blit(song_text, (90, y))
        
        # Draw scroll indicators if needed
        if self.scroll_offset > 0:
            up_arrow = self.font_medium.render("▲ More above", True, (100, 100, 100))
            self.display.blit(up_arrow, (self.display.get_width() // 2 - up_arrow.get_width() // 2, 100))
        
        if self.scroll_offset + self.max_visible < len(self.songs):
            down_arrow = self.font_medium.render("▼ More below", True, (100, 100, 100))
            self.display.blit(down_arrow, (self.display.get_width() // 2 - down_arrow.get_width() // 2, 
                                           list_start_y + self.max_visible * item_height + 10))
        
        # Draw instructions at bottom
        instructions = [
            "↑/↓: Navigate  |  Enter: Play  |  Q: Quit"
        ]
        for i, instruction in enumerate(instructions):
            text = self.font_small.render(instruction, True, (120, 120, 120))
            self.display.blit(text, (self.display.get_width() // 2 - text.get_width() // 2, 
                                     self.display.get_height() - 40 + i * 20))
    
    def handle_event(self, event) -> str | None:
        """Handle keyboard input. Returns selected song path or None."""
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_UP:
                self.selected_index = max(0, self.selected_index - 1)
                # Adjust scroll
                if self.selected_index < self.scroll_offset:
                    self.scroll_offset = self.selected_index
            elif event.key == pg.K_DOWN:
                self.selected_index = min(len(self.songs) - 1, self.selected_index + 1)
                # Adjust scroll
                if self.selected_index >= self.scroll_offset + self.max_visible:
                    self.scroll_offset = self.selected_index - self.max_visible + 1
            elif event.key == pg.K_RETURN or event.key == pg.K_KP_ENTER:
                if self.songs:
                    return self.songs[self.selected_index]
            elif event.key == pg.K_q:
                return "QUIT"
        return None


class MidiPlayer:
    """Main MIDI player with visualization."""
    
    def __init__(self, midi_file_path: str, display: pg.surface.Surface) -> None:
        self.time = 0
        self.running = True
        self.paused = False
        self.speed = 1.0  # Playback speed multiplier
        self.clock = pg.time.Clock()
        self.song_path = midi_file_path
        self.song_name = os.path.basename(midi_file_path)
        self.display = display

        self.midiFile = MidiFile(midi_file_path, clip=True)
        self.total_time = self.calculate_total_time()
        
        pg.display.set_caption(f'Playing: {self.song_name}')
        pg.mixer.set_num_channels(100)

        self.background = self.create_background()
        self.piano = Piano()
        self.piano_roll = PianoRoll(self.midiFile)
        
        # Fonts for UI
        self.font_small = pg.font.Font(None, 24)
        self.font_medium = pg.font.Font(None, 28)

    def calculate_total_time(self) -> float:
        """Calculate total duration of the MIDI file."""
        total = 0
        for msg in self.midiFile:
            total += msg.time
        return total

    def play_notes(self):
        """Play MIDI notes in a separate thread."""
        for msg in self.midiFile:
            if not self.running:
                return
            if not msg.is_meta:
                # Handle pause
                while self.paused and self.running:
                    pg.time.delay(50)
                
                if not self.running:
                    return
                    
                # Apply speed multiplier to timing
                adjusted_time = msg.time / self.speed
                divider = round(10 + adjusted_time * 100)
                for _ in range(divider):
                    # Check for pause during delay
                    while self.paused and self.running:
                        pg.time.delay(50)
                    if not self.running:
                        return
                    pg.time.delay(round((adjusted_time * 1000) / divider))
                    self.time += msg.time / divider  # Keep original time for visualization sync
                    
                if msg.type == "note_on":
                    self.piano.play_key(
                        midi_number_to_note(msg.note), msg.velocity)
                elif msg.type == "note_off":
                    self.piano.stop_key(midi_number_to_note(msg.note))

        pg.time.delay(2000)
        self.running = False

    def create_background(self):
        """Create the background surface."""
        background = pg.Surface((1248, 500))
        background.fill((30, 30, 35))  # Dark background
        try:
            image = pg.image.load('doodad.png')
            background.blit(image, (0, 0))
        except:
            pass  # If doodad.png doesn't exist, just use solid color
        return background

    def draw_ui_overlay(self):
        """Draw UI overlay with controls info and progress."""
        # Semi-transparent overlay at top
        overlay = pg.Surface((1248, 35), pg.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.display.blit(overlay, (0, 0))
        
        # Draw song name (left)
        name_text = self.font_small.render(f"♪ {self.song_name}", True, (200, 200, 200))
        self.display.blit(name_text, (10, 8))
        
        # Draw progress (center)
        if self.total_time > 0:
            progress = min(self.time / self.total_time, 1.0)
            time_str = f"{int(self.time // 60)}:{int(self.time % 60):02d} / {int(self.total_time // 60)}:{int(self.total_time % 60):02d}"
        else:
            progress = 0
            time_str = "0:00 / 0:00"
        
        # Progress bar
        bar_width = 200
        bar_x = (1248 - bar_width) // 2
        pg.draw.rect(self.display, (60, 60, 60), (bar_x, 12, bar_width, 10), border_radius=5)
        pg.draw.rect(self.display, (100, 200, 255), (bar_x, 12, int(bar_width * progress), 10), border_radius=5)
        
        # Time text
        time_text = self.font_small.render(time_str, True, (180, 180, 180))
        self.display.blit(time_text, (bar_x + bar_width + 10, 8))
        
        # Draw controls info (right)
        if self.paused:
            status = "⏸ PAUSED"
            status_color = (255, 200, 100)
        else:
            status = "▶ Playing"
            status_color = (100, 255, 150)
        
        speed_text = f"Speed: {self.speed:.1f}x"
        controls_text = self.font_small.render(f"{status}  |  {speed_text}  |  [Space] Pause  [+/-] Speed  [Esc] Menu", True, status_color)
        self.display.blit(controls_text, (1248 - controls_text.get_width() - 10, 8))

    def handle_event(self, event) -> str | None:
        """Handle keyboard input. Returns 'MENU' to go back to menu, None otherwise."""
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_SPACE:
                self.paused = not self.paused
            elif event.key == pg.K_PLUS or event.key == pg.K_EQUALS or event.key == pg.K_KP_PLUS:
                self.speed = min(2.0, self.speed + 0.1)
            elif event.key == pg.K_MINUS or event.key == pg.K_KP_MINUS:
                self.speed = max(0.5, self.speed - 0.1)
            elif event.key == pg.K_ESCAPE:
                self.running = False
                return "MENU"
            elif event.key == pg.K_r:
                # Restart song
                self.running = False
                return "RESTART"
        return None

    def run(self) -> str:
        """Main playback loop. Returns 'MENU' or 'QUIT'."""
        # Start playing MIDI file in separate thread
        thread = Thread(target=self.play_notes)
        thread.start()

        result = "MENU"
        
        # Pygame main loop
        while self.running:
            self.clock.tick(50)

            # Calculate piano roll offset
            offset = self.time * 100 + 400

            # Update screen
            self.display.blit(self.background, (0, 0))
            self.piano_roll.draw(self.display, offset)
            self.piano.draw_keys(self.display)
            self.draw_ui_overlay()
            pg.display.flip()

            # Handle events
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    self.running = False
                    result = "QUIT"
                else:
                    action = self.handle_event(event)
                    if action:
                        result = action

        # Make sure thread has stopped before ending
        if thread.is_alive():
            thread.join()
        
        return result


class Main:
    """Main application class with song selection and playback."""
    
    def __init__(self) -> None:
        pg.init()
        self.display = pg.display.set_mode((1248, 500))
        pg.display.set_caption('Piano MIDI Visualizer')
        pg.mixer.set_num_channels(100)
        self.clock = pg.time.Clock()
        
    def run(self):
        """Main application loop."""
        # Check if a MIDI file was provided as command line argument
        if len(sys.argv) > 1:
            midi_file = sys.argv[1]
            if os.path.exists(midi_file):
                self.play_song(midi_file)
                return
            else:
                print(f"File not found: {midi_file}")
        
        # Show song selection menu
        self.show_menu()
    
    def show_menu(self):
        """Show the song selection menu."""
        selector = SongSelector(self.display)
        
        running = True
        while running:
            self.clock.tick(30)
            
            selector.draw()
            pg.display.flip()
            
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    running = False
                else:
                    result = selector.handle_event(event)
                    if result == "QUIT":
                        running = False
                    elif result:
                        # A song was selected
                        action = self.play_song(result)
                        if action == "QUIT":
                            running = False
                        # Otherwise, continue showing menu
    
    def play_song(self, midi_file: str) -> str:
        """Play a MIDI file. Returns 'MENU' or 'QUIT'."""
        while True:
            try:
                player = MidiPlayer(midi_file, self.display)
                result = player.run()
                if result == "RESTART":
                    continue  # Restart the same song
                return result
            except Exception as e:
                print(f"Error playing {midi_file}: {e}")
                return "MENU"


if __name__ == '__main__':
    app = Main()
    app.run()
    pg.quit()
