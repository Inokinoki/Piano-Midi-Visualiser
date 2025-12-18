from key import Key
from keymap import create_keymap, note_to_midi_number
import pygame as pg
from threading import Thread
import colorsys


class Piano:
    def __init__(self) -> None:
        self.keys = self.load_keys()
        self.white_key_surface, self.black_key_surface = self.create_key_surfaces()
        self.white_pressed_surface = pg.surface.Surface(
            (1248, 100), pg.SRCALPHA, 32).convert_alpha()
        self.black_pressed_surface = pg.surface.Surface(
            (1248, 100), pg.SRCALPHA, 32).convert_alpha()

    def get_note_color(self, note: str, alpha: int = 220) -> tuple[int, int, int, int]:
        """Generate a color based on the note pitch with a gradient from purple to yellow."""
        midi_num = note_to_midi_number(note)
        # Normalize MIDI number to 0-1 range (piano range is 21-108)
        normalized = (midi_num - 21) / (108 - 21)
        
        # Create a color gradient: purple -> red -> orange -> yellow
        # Using HSV color space for smooth gradient
        hue = 0.8 - (normalized * 0.65)
        saturation = 0.85
        value = 0.9
        
        r, g, b = colorsys.hsv_to_rgb(hue, saturation, value)
        return (int(r * 255), int(g * 255), int(b * 255), alpha)

    def draw_keys(self, surface):
        self.draw_pressed()
        surface.blit(self.white_key_surface, (0, 400))
        surface.blit(self.white_pressed_surface, (0, 400))
        surface.blit(self.black_key_surface, (0, 400))
        surface.blit(self.black_pressed_surface, (0, 400))

    def draw_pressed(self):
        self.white_pressed_surface.fill((0, 0, 0, 0))
        self.black_pressed_surface.fill((0, 0, 0, 0))
        black_dict = {
            'c': 2, 'd': 3, 'f': 5, 'g': 6, 'a': 7
        }
        white_dict = {
            'c': 2, 'd': 3, 'e': 4, 'f': 5, 'g': 6, 'a': 7, 'b': 8
        }

        for key in self.keys.items():
            if key[1].is_pressed:
                pressed_colour = self.get_note_color(key[0])
                # Checks if is a sharp note
                if key[0][-1] == '#':
                    if key[0] == 'a0#':
                        pg.draw.rect(self.black_pressed_surface, pressed_colour, (16, 0, 14, 70),
                                     border_radius=5)
                    else:
                        pg.draw.rect(self.black_pressed_surface, pressed_colour, (16 + 24 * black_dict[key[0][0]] + 24 * 7 * (int(key[0][1]) - 1), 0, 14, 70),
                                     border_radius=5)
                else:
                    if key[0] == 'a0':
                        pg.draw.rect(self.white_pressed_surface,
                                     pressed_colour, (0, 0, 24, 100), border_radius=5)
                    elif key[0] == 'b0':
                        pg.draw.rect(self.white_pressed_surface,
                                     pressed_colour, (24, 0, 24, 100), border_radius=5)
                    else:
                        pg.draw.rect(self.white_pressed_surface,
                                     pressed_colour, (24 * white_dict[key[0][0]] + (int(key[0][1]) - 1) * 24 * 7, 0, 24, 100), border_radius=5)

    def create_key_surfaces(self):
        white_keys = pg.surface.Surface(
            (1248, 100))
        black_keys = pg.surface.Surface(
            (1248, 100), pg.SRCALPHA, 32).convert_alpha()
        for i in range(52):
            pg.draw.rect(white_keys, (200, 200, 200), (i * 24, 0, 24, 100),
                         border_radius=5)
            pg.draw.rect(white_keys, (255, 255, 255), (i * 24, 0, 24, 93),
                         border_radius=5)
            pg.draw.rect(white_keys, (0, 0, 0), (i * 24, 0, 24, 100),
                         width=1, border_radius=5)

        for i in range(50):
            if i not in [1, 4, 8, 11, 15, 18, 22, 25, 29, 32, 36, 39, 43, 46]:
                pg.draw.rect(black_keys, (150, 150, 150), (i * 24 + 16, 0, 14, 68),
                             border_bottom_left_radius=2, border_bottom_right_radius=2)
                pg.draw.rect(black_keys, (0, 0, 0), (i * 24 + 16 + 2, 0, 10, 70),
                             border_bottom_left_radius=2, border_bottom_right_radius=2)

        return (white_keys, black_keys)

    def play_key(self, key_name: str, velocity) -> None:
        # thread = Thread(target=self.keys[key_name].play, args=[velocity])
        # thread.start()
        self.keys[key_name].play(velocity)

    def stop_key(self, key_name: str) -> None:
        # thread = Thread(target=self.keys[key_name].stop)
        # thread.start()
        self.keys[key_name].stop()

    def load_keys(self) -> dict[str, Key]:
        keymap = create_keymap()

        return {
            k: Key(k, keymap[k], i) for i, k in enumerate(keymap)
        }
