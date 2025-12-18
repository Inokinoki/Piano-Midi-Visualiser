
# Piano MIDI Visualizer 🎹

A beautiful program created using Python and Pygame to visualize and play piano MIDI files with colorful falling notes.

## Screenshot

![App Screenshot](Screenshot.png)

## Features

- **Colorful Falling Notes**: Notes are colored based on pitch, creating a beautiful gradient from purple (low) to yellow (high)
- **Song Selection Menu**: Browse and select MIDI files from the `songs/` folder with an intuitive GUI
- **Playback Controls**: Pause, resume, and adjust playback speed
- **Progress Bar**: See your position in the song with a visual progress bar
- **Velocity-Based Brightness**: Louder notes appear brighter and more saturated
- **Piano Key Highlighting**: Keys light up with matching colors when notes are played

## Controls

| Key | Action |
|-----|--------|
| `↑` / `↓` | Navigate song list |
| `Enter` | Play selected song |
| `Space` | Pause / Resume playback |
| `+` / `=` | Increase playback speed |
| `-` | Decrease playback speed |
| `Esc` | Return to song menu |
| `R` | Restart current song |
| `Q` | Quit application |

## Run Locally

Clone the project

```bash
git clone git@github.com:hwcrane/Piano-Midi-Visualiser.git
```

Go to the project directory

```bash
cd Piano-Midi-Visualiser
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run the program (with song selection menu)

```bash
python main.py
```

Or play a specific MIDI file directly

```bash
python main.py path-to-midi-file.mid
```

## Adding Songs

Place your MIDI files in the `songs/` folder. The application will automatically detect them in the song selection menu.

## Requirements

- Python 3.8+
- pygame >= 2.5.0
- mido >= 1.3.0

