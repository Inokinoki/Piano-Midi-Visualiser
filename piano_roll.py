import pygame as pg
from mido import MidiFile
from keymap import midi_number_to_note, note_to_midi_number
import colorsys


class PianoRoll:
    def __init__(self, midiFile: MidiFile) -> None:
        self.transcribed_song = self.transcribe_song(midiFile)
        self.surface = self.draw_all_notes_to_surface()
        self.height = self.surface.get_height()

    def draw(self, surface: pg.surface.Surface, offset: float) -> None:
        surface.blit(self.surface, (0, -self.height + offset))

    def transcribe_song(self, song: MidiFile) -> list[tuple[str, float, float, int]]:
        # [note, start_time, end_time, velocity]
        note_history = []
        # [note, start_time, velocity]
        playing_notes = []

        time = 0
        for msg in song:
            if not msg.is_meta:
                time += msg.time
                if msg.type == "note_off" or msg.type == "note_on" and msg.velocity == 0:
                    note = midi_number_to_note(msg.note)
                    note_index = index_of_note(note, playing_notes)
                    if note_index >= 0:
                        played_note = playing_notes.pop(note_index)
                        played_note.append(time)
                        note_history.append(played_note)
                elif msg.type == "note_on":
                    note = midi_number_to_note(msg.note)
                    playing_notes.append([note, time, msg.velocity])
        return note_history

    def get_note_color(self, note: str, velocity: int = 127) -> tuple[int, int, int]:
        """Generate a color based on the note pitch with a gradient from purple to yellow."""
        midi_num = note_to_midi_number(note)
        # Normalize MIDI number to 0-1 range (piano range is 21-108)
        normalized = (midi_num - 21) / (108 - 21)
        
        # Create a color gradient: purple -> red -> orange -> yellow
        # Using HSV color space for smooth gradient
        # Hue goes from 0.8 (purple) to 0.15 (yellow/orange) 
        hue = 0.8 - (normalized * 0.65)
        saturation = 0.8 + (velocity / 127) * 0.2  # Higher velocity = more saturated
        value = 0.7 + (velocity / 127) * 0.3  # Higher velocity = brighter
        
        r, g, b = colorsys.hsv_to_rgb(hue, saturation, value)
        return (int(r * 255), int(g * 255), int(b * 255))

    def draw_note_with_gradient(self, surface: pg.surface.Surface, note: str, 
                                 x: int, y: int, width: int, height: int, velocity: int):
        """Draw a note with a vertical gradient effect."""
        base_color = self.get_note_color(note, velocity)
        
        # Create gradient effect - lighter at bottom, darker at top
        if height <= 10:
            pg.draw.rect(surface, base_color, (x, y, width, height), border_radius=3)
            # Add subtle border
            darker = tuple(max(0, c - 30) for c in base_color)
            pg.draw.rect(surface, darker, (x, y, width, height), width=1, border_radius=3)
        else:
            # Draw gradient from top to bottom
            num_steps = min(height, 20)
            step_height = height // num_steps
            
            for i in range(num_steps):
                # Interpolate from darker (top) to lighter (bottom)
                factor = i / num_steps
                r = int(base_color[0] * (0.6 + 0.4 * factor))
                g = int(base_color[1] * (0.6 + 0.4 * factor))
                b = int(base_color[2] * (0.6 + 0.4 * factor))
                color = (min(255, r), min(255, g), min(255, b))
                
                rect_y = y + i * step_height
                rect_height = step_height if i < num_steps - 1 else height - i * step_height
                pg.draw.rect(surface, color, (x, rect_y, width, rect_height))
            
            # Draw rounded corners and border
            pg.draw.rect(surface, base_color, (x, y, width, height), border_radius=5)
            darker = tuple(max(0, c - 40) for c in base_color)
            pg.draw.rect(surface, darker, (x, y, width, height), width=2, border_radius=5)
            
            # Add highlight at bottom
            lighter = tuple(min(255, c + 40) for c in base_color)
            pg.draw.rect(surface, lighter, (x + 2, y + height - 6, width - 4, 4), border_radius=2)

    def draw_all_notes_to_surface(self) -> pg.surface.Surface:
        black_dict = {
            'c': 2, 'd': 3, 'f': 5, 'g': 6, 'a': 7
        }

        white_dict = {
            'c': 2, 'd': 3, 'e': 4, 'f': 5, 'g': 6, 'a': 7, 'b': 8
        }

        if not self.transcribed_song:
            return pg.Surface((1248, 500))
            
        surface_height = round(self.transcribed_song[-1][2] * 100) + 500
        surface = pg.Surface((1248, surface_height))
        surface.fill((30, 30, 35))  # Darker background
        
        # Draw grid lines for each octave
        for i in range(8):
            pg.draw.line(surface, (50, 50, 55),
                         (48 + 7 * i * 24, 0), (48 + 7 * i * 24, surface_height))

        for note_data in self.transcribed_song:
            note = note_data[0]
            start = note_data[1]
            velocity = note_data[2] if len(note_data) > 2 else 127
            end = note_data[3] if len(note_data) > 3 else note_data[2]
            
            s = round(start * 100)
            nend = round(end * 100)
            length = max(nend - s, 10)
            nstart = surface_height - s - length

            if note[-1] == '#':
                if note == 'a0#':
                    self.draw_note_with_gradient(surface, note, 16, nstart, 14, length, velocity)
                else:
                    x = 16 + 24 * black_dict[note[0]] + 24 * 7 * (int(note[1]) - 1)
                    self.draw_note_with_gradient(surface, note, x, nstart, 14, length, velocity)
            else:
                if note == 'a0':
                    self.draw_note_with_gradient(surface, note, 0, nstart, 24, length, velocity)
                elif note == 'b0':
                    self.draw_note_with_gradient(surface, note, 24, nstart, 24, length, velocity)
                else:
                    x = 24 * white_dict[note[0]] + (int(note[1]) - 1) * 24 * 7
                    self.draw_note_with_gradient(surface, note, x, nstart, 24, length, velocity)
        return surface


def index_of_note(note, arr) -> int:
    for i, n in enumerate(arr):
        if n[0] == note:
            return i
    return -1
