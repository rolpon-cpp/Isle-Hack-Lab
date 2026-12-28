<p align="center"><img src="art/banner.jpg" alt="Isle Hack Lab: a prisoner in orange stands in front of the locked lab door in a storm, with the bypass console in both hands" width="100%"></p>

<h1 align="center">Isle Hack Lab</h1>

<p align="center">A browser-based trainer for the hacking puzzle of the Roblox game Isle, and a study of how a program can solve it.</p>

<p align="center"><a href="https://rolpon-cpp.github.io/Isle-Hack-Lab/practice.html"><img src="art/play.png" alt="Play in your browser" width="380"></a></p>

<p align="center">
<a href="#practice-game">Practice game</a> &nbsp;·&nbsp; <a href="GUIDE.md">Strategy guide</a> &nbsp;·&nbsp; <a href="#solver-beta">Solver (beta)</a> &nbsp;·&nbsp; <a href="#how-it-works">How it works</a> &nbsp;·&nbsp; <a href="#test-results">Test results</a> &nbsp;·&nbsp; <a href="#ai-disclaimer">AI disclaimer</a>
</p>

> [!NOTE]
> **Unofficial fan project**, not affiliated with Badorkbee (the makers of Isle) or Roblox.
> **Made with AI:** the code, texts and pictures were created with Claude, an AI model by Anthropic. See the [AI disclaimer](#ai-disclaimer).

## Overview
Doors and crates in Isle are locked with a puzzle called **Unknown Sequence**: a set of digits, a hidden formula and limited time. This repository contains:

| Part | Description |
|---|---|
| [Practice game](#practice-game) | An accurate copy of the puzzle with a coach, focused exercises and sound. Runs in any modern browser |
| [Strategy guide](GUIDE.md) | How to solve the puzzle by hand, without mathematics |
| [Solver (beta)](#solver-beta) | A Windows program that reads the puzzle from the screen, derives the formulas and enters the solution |

<p align="center"><img src="art/demo.gif" alt="The coach of the practice game plays a Level 3 puzzle" width="80%"></p>

## Practice game
**[Open the practice game](https://rolpon-cpp.github.io/Isle-Hack-Lab/practice.html)**. There is nothing to install and no account, and the page sends no data. For offline use, download the repository (Code, then Download ZIP) and open `practice.html`.

| Exercise | Purpose |
|---|---|
| **Full hack** | Random puzzles of Levels 1 to 4 as in the game, or custom ones with as many inputs and outputs as your computer can take |
| **SUPER HARD** | 7 inputs and 4 outputs. Not in the game, and not fair |
| **Small or BIG** | Trains the most important step: identifying what each box does |
| **Last two boxes** | Trains a fast finish |
| **Gas door** | The security door of the lab, with one to three oxygen tanks and gas already flowing in. Oxygen, health and timing follow a recording of the real game. Switching tanks restarts the console with new random digits, so you have to remember yours |

**Features**
- A coach that explains what your last clicks reveal, and hints that range from a small nudge to the full formula.
- Value bypasses (the digits the game fills in over time) can be switched off for a harder challenge.
- Puzzle codes, to replay a puzzle or share it with others.
- Statistics, stored only in your browser.
- Sound effects: the console sounds of the game, and recorded switches, locks, doors, gas and breathing for everything else. Press **M** to mute; the volume is under Settings. Sources: [SOUNDS.md](SOUNDS.md).

<p align="center"><img src="art/gas-door.png" alt="The Gas door exercise with two oxygen tanks" width="80%"></p>

## Solver (beta)
The solver was built as a technical study. It works on the practice page, which is where it should be used.

> [!WARNING]
> **Do not use the solver on public servers.** The game's page states that exploiting leads to a permanent ban without appeal. A program that clicks for you may be treated as exploiting, even in a private server, and it is unfair to other players.

### Installation
1. Install [Python](https://www.python.org/downloads/) 3.10 or newer with "Add python.exe to PATH" enabled.
2. Run `Start Solver.cmd`. On first start it installs numpy, opencv-python-headless and mss into its own folder.
3. Open a puzzle in `practice.html` and press **F8**. Do not move the mouse while it works.

**To stop it:** press T or F6, move the mouse, or switch to another window.

The window shows each step of the solution: which box is tested, how many formulas still fit, which formula is used and how far away the nearest solution is.

<details><summary><b>Command line options</b></summary>

Run `pip install -r requirements.txt`, then `python solver/main.py`.

| Option | Effect |
|---|---|
| `look` | Reads the puzzle once and never touches the mouse |
| `solve` | Solves one puzzle |
| `--key F9` | Uses another key |
| `--gap 0.25` | Clicks more slowly |
| `--log` | Saves the readings in `logs/` on your computer |
</details>

<details><summary><b>Troubleshooting</b></summary>

| Problem | Solution |
|---|---|
| "No puzzle found" | Make sure nothing covers the boxes, and enlarge the window: boxes should be at least 40 pixels high |
| It stops with "did not change" | Use `--gap 0.25`. With very long numbers, enlarge the window |
| Nothing happens on F8 | Click into the window with the puzzle first |
| Colours look washed out | Turn off HDR in the Windows display settings |
</details>

## How it works
**The puzzle.** Each output is a chain of nested operations that uses every box once, for example `C * (E * (B * D + A - 4) + 8)`. All 25 hacks examined for this project follow this pattern.

| Step | File | Method |
|---|---|---|
| Reading | [`reader.py`](solver/reader.py) | Locates the boxes by their frames and compares each digit with stored shapes. Two independent methods must agree; otherwise the number counts as unread and is never guessed |
| Finding the formulas | [`formulas.py`](solver/formulas.py) | Clicks each box a few times and takes the formula apart from the outside: constant steps of 1 are sums, common factors are products, perfect squares are squares |
| Clicking | [`screen.py`](solver/screen.py) | Uses normal Windows mouse input and compares the result of every click with the prediction |

**Known limitation:** about 1 in 200 random puzzles is not solved within 150 clicks, mostly those with nested squares.

## Test results
| Test | Result |
|---|---|
| 52 pictures of the real puzzle, scaled to 8 sizes from 800x450 to 3840x2160 | 3,484 of 3,488 numbers read, 4 unread, none wrong |
| Drawn puzzles in 12 screen formats, including 21:9, 32:9, 4:3 and 16:10 | All read |
| Solver against the practice page in 7 window sizes (in memory, without a real mouse) | 45 of 46 solved |
| Random formulas with 3, 4 and 5 boxes, 200 each | 199 of 200 solved for each size |
| Solver with a real mouse | Tried by hand on one Windows 11 computer: works, not measured. The step-by-step output was added later and has only been tested without a real mouse |
| Solver on a second computer | **Not tested**, hence the beta label |
| Practice page | Tested in the Chrome and Edge engine in 9 window sizes, and on one phone. Not tested in Firefox or Safari |
| Sound effects | Automated checks in the Chrome engine: every sound decodes, plays and belongs to the right action |

To run the solver tests: `pip install pytest`, then `python -m pytest tests`. They need no game, screen or mouse. `python tests/bench.py` plays random puzzles.

## AI disclaimer
This project was made with **Claude**, an AI model by Anthropic, under the direction of a person.

- **Created by AI:** the program code, the practice page, the texts, the pictures and the mixing of the sound effects. The recordings used in the sounds are not AI-generated.
- **Reliability:** AI-generated code and explanations can contain mistakes. The tests above show what was checked; there has been no independent review.
- **Use:** the software is provided as is, without warranty. Read the code before you run the solver.

## Credits and licence
- **Isle** is made by [Badorkbee](https://www.roblox.com/games/3095204897/Isle). If you enjoy the puzzle, play the game.
- **Pictures:** original 3D renders inspired by the look of the game. No images or models were taken from it.
- **Sounds:** the console sounds come from Isle and belong to its makers. All other recordings are public domain (CC0). See [SOUNDS.md](SOUNDS.md).
- **Licence:** the code and pictures are available under the [MIT licence](LICENSE). The console sounds of the game are not covered by it.
