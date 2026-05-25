# 8-Ball Billiards

A two-player 8-ball pool game built in Python with a physics engine, full billiards rules, and an interactive aiming system.

## Demo

![Gameplay](menuBackground.png)

## Features

- **Physics engine** — ball movement with friction, elastic wall bounces, and momentum-conserving ball-ball collisions
- **Full 8-ball rules** — solid/stripe group assignment, foul detection (cue ball sunk), illegal 8-ball pocketing, win/loss logic
- **Interactive aiming** — click and drag to aim; shot power scales with drag distance and is shown via a live power bar
- **Aiming guide** — dashed trajectory line shows projected cue ball path
- **HUD** — active player indicator, per-player ball counts, foul messages, game-over overlay

## How to Play

| Action | Control |
|--------|---------|
| Aim & shoot | Click cue ball → drag → release |
| Restart game | `R` |
| Return to menu | `M` |
| Demo: win condition | `1` |
| Demo: turn flow | `2` |

**Rules:**
1. First ball sunk assigns your group (solids 1–7 or stripes 9–15).
2. Sink all your group's balls, then pocket the 8-ball to win.
3. Sinking the cue ball is a foul — your turn ends.
4. Pocketing the 8-ball before clearing your group loses the game.

## Installation

```bash
pip install cmu-graphics
python billiards.py
```

## Project Structure

```
billiards.py        # Game logic, physics, rendering
menuBackground.png  # Menu screen background
```

## Implementation Notes

- Ball-ball collisions use 1D elastic collision along the normal axis (`resolveCollision`)
- Turn logic tracks whether the current player sank a correct ball to decide if the turn continues
- MVC pattern: model (Ball class + app state), controller (mouse/key handlers), view (draw functions)

## Background

Built as a term project for CMU 15-112 (Fundamentals of Programming and Computer Science).
