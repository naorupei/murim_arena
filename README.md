# Murim Arena

A 2D fighting game in Python and pygame with a four-fighter tournament.
You can play with the keyboard, with webcam hand gestures (MediaPipe), or both at once.

## Setup
```bash
pip install -r requirements.txt   # use your existing dependency list
python main.py                    # keyboard + camera
python main.py --keyboard         # keyboard only
```

## Controls
| Action | Keyboard | Gesture |
|---|---|---|
| Move | A / D | Open palm on the left / right of the frame |
| Jump | W | Three fingers up |
| Attack | J | Two fingers |
| Block | K | Fist |
| Restart tournament | R | |
| Back to menu | M | |
| Quit | Esc | |

If the camera fails, the game keeps running on the keyboard and shows the reason on the bottom line.

## Tournament
Semifinal: you vs LEE. KANG vs BAEK is simulated. Final: you vs the winner,
one difficulty level higher. Lose once and you are eliminated.

## Sounds (optional)
Put `.wav` files in `assets/sounds/`, named after the events (for example
`win.wav`, `lose.wav`). Missing files are silently skipped.

## Tests
```bash
pytest -v
```