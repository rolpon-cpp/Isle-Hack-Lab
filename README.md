<p align="center"><img src="art/banner.jpg" alt="Isle Hack Lab: a prisoner in orange stands in front of the locked lab door in a storm, with the bypass console in both hands" width="100%"></p>

<p align="center"><b>Learn the hacking puzzle of the Roblox game Isle, until you can do it before the oxygen runs out.</b></p>

<p align="center"><a href="https://rolpon-cpp.github.io/Isle-Hack-Lab/practice.html"><img src="art/play.png" alt="Play in your browser" width="380"></a></p>

<p align="center">
<a href="#play">Play</a> &nbsp;·&nbsp; <a href="GUIDE.md">Guide</a> &nbsp;·&nbsp; <a href="#the-solver-beta">Solver (beta)</a> &nbsp;·&nbsp; <a href="#how-it-works">How it works</a>
</p>

Somewhere below the island is a lab. Its doors and crates are locked with a number puzzle called **Unknown Sequence**: a few boxes, a hidden formula and very little time. This project is a place to practice it as often as you like, and a study of how a computer can solve it.

> **Unofficial fan project.** Not connected to Badorkbee, the makers of Isle, or to Roblox.

<p align="center"><img src="art/demo.gif" alt="The coach of the practice game plays a Level 3 puzzle" width="80%"></p>

## Play
**[Open the practice game](https://rolpon-cpp.github.io/Isle-Hack-Lab/practice.html)**. Nothing to install, no account, runs on phones too, and the game sends nothing anywhere.

To play offline, download the project (green button "Code", then "Download ZIP") and open `practice.html` with a double click. It is one file.

| | |
|---|---|
| **Full hack** | Endless random puzzles, Levels 1 to 4 as in the game, or your own mix |
| **Small or BIG** | Trains the most important step: finding out what each box does |
| **Last two boxes** | Trains the quick finish |
| **Gas door** | The security door of the lab. One to three oxygen tanks, and the gas is already coming in |

- A coach tells you what your last clicks mean. Hints go from a small push to the full formula.
- **Value bypasses**, the free digits of the game, can be switched off if you want it harder.
- Every puzzle has a code (Settings). Send it to a friend and you both get the same puzzle.
- "Progress" keeps your times, on your device only.

**Never hacked before?** The [guide](GUIDE.md) explains it in a few minutes, without any maths.

<p align="center"><img src="art/gas-door.png" alt="The Gas door exercise with two oxygen tanks" width="80%"></p>

## The solver (beta)
A program for Windows that looks at the puzzle on the screen, works out the hidden formulas and enters the solution. It is here because it was fun to build and because it shows how the puzzle works inside.

> [!WARNING]
> **Do not use it on public servers.** The page of the game says that exploiting leads to a permanent ban that cannot be appealed. Nobody can promise you that a program which clicks for you does not count, not even in a private server. It is also unfair to the people you play with. It works on the practice page without any risk: use it there.

1. Install [Python](https://www.python.org/downloads/) 3.10 or newer, with "Add python.exe to PATH" ticked.
2. Start `Start Solver.cmd`. The first time it installs three packages into its own folder: numpy, opencv-python-headless and mss.
3. Open a puzzle in `practice.html`, press **F8** and leave the mouse alone.

**Stop:** T, F6, moving the mouse, or switching to another window.

<details><summary>Start it by hand</summary>

`pip install -r requirements.txt`, then `python solver/main.py`. `look` only reads the puzzle and never touches the mouse, `solve` solves one puzzle, `--key F9` takes another key, `--gap 0.25` clicks slower, `--log` saves what it read in `logs/` on your computer.
</details>

<details><summary>If something does not work</summary>

| Problem | Try |
|---|---|
| "No puzzle found" | Nothing may cover the boxes. Make the window larger: boxes should be at least 40 pixels high |
| It stops with "did not change" | `--gap 0.25`. With very long numbers: a larger window |
| Nothing happens on F8 | Click into the window with the puzzle first |
| Colours look washed out | Turn HDR off in the Windows display settings |
</details>

### What was tested, and what was not
| Test | Result |
|---|---|
| 52 pictures of the real puzzle, scaled to 8 sizes from 800x450 to 3840x2160 | 3,484 of 3,488 numbers read, 4 unread, none wrong |
| Drawn puzzles in 12 screen shapes, also 21:9, 32:9, 4:3 and 16:10 | all read |
| Against the practice page in 7 window sizes (page kept in memory, no real mouse) | 45 of 46 solved |
| Random formulas with 3, 4 and 5 boxes, 200 each | 199 of 200 solved each |
| This version with the real mouse, first start included | tried by hand on one Windows 11 computer: works, nothing measured |
| On a second computer | **not tried yet**, that is why it is a beta |
| Practice page | Chrome and Edge engine, 9 window sizes, one phone. Firefox and Safari not tried |

## How it works
**The puzzle.** Every output is a chain of steps around one another, with each box used once, for example `C * (E * (B * D + A - 4) + 8)`. That is what all 25 hacks we looked at had in common.

**Reading** ([`reader.py`](solver/reader.py)). Dark boxes with straight white or green frames, several of one size, make a puzzle. Digits are compared with the shapes of the print. Two different ways of reading have to agree, otherwise the number counts as unread and is never guessed.

**Finding the formula** ([`formulas.py`](solver/formulas.py)). The program clicks each box a little and takes the formula apart from the outside: what always moves by 1 is added, what the rest is proportional to is a factor, what is a square everywhere gets its root taken. Then it goes to the nearest solution and compares every step with its prediction.

**Clicking** ([`screen.py`](solver/screen.py)). Normal Windows mouse input, with a check after every click.

**Known limit:** about 1 in 200 random puzzles is not solved within 150 clicks, mostly with squares inside squares.

**Tests:** `pip install pytest`, then `python -m pytest tests`. They draw their own puzzles and need no game, no screen and no mouse. `python tests/bench.py` plays random puzzles.

## Credits
Isle is made by [Badorkbee](https://www.roblox.com/games/3095204897/Isle). If you like the puzzle, play the game. The banner and the icon are our own 3D renders, inspired by the look of the game: no pictures or models were taken from it.

The code and the pictures were made with Claude (Anthropic). [MIT licence](LICENSE).
