# Isle hacking guide: least thinking first

Practice all of this in `practice.html`.

## The one rule
**When only 2 boxes are left, stop thinking and sweep.**

Sweep = left-click box 1 nine times, so that it shows every digit once. Nothing? Click box 2 once, then box 1 nine times again. Repeat until both lines are green. At most 99 clicks, and it always works, because the free digits belong to a real solution.

## Way 1: no thinking (wait and sweep)

| Level | Boxes | Wait for | Time | Then |
|---|---|---|---|---|
| 1 | 2 | nothing | 0:00 | sweep |
| 2 | 3 | 1 free digit | 1:00 | sweep the other 2 |
| 3 | 4 | 2 free digits | 2:20 | sweep the other 2 |
| 4 | 5 | 3 free digits | 4:00 | sweep the other 2 |

- Keep the hack open while you wait: closing it seems to start the timer again (seen once, not tested further).
- One more free digit at Level 2 or 3 (80 or 100 s later) leaves 1 box: at most 9 clicks.
- Level 1 can be very easy: the one we met was just A x B with target 0, so one box at 0 solves it.

## Way 2: a little thinking (faster)
Do this while the timer runs. If it does not work out, Way 1 finishes the hack anyway.

1. Set every box to 0.
2. Click one box to 1, look at both outputs, click it back to 0. Do this for every box and write down for each output: moved by exactly 1 = **small**, anything else (nothing, or more than 1) = **BIG**. To be sure about a small one, set the other boxes to 2 and test it again: still exactly 1? Then it really is small.
3. Take one output. Change only its BIG boxes (none of them at 0) until the number is close to the target, about 9 away or less.
4. Use its small boxes to hit the target. The line turns green.
5. Now the other output. Every box changes both outputs, so **trade**: click one box, then a second one that brings the first line back to green. Boxes that move the green output by the same amount are a team: any two of them can trade, one up, one down.
6. Try different pairs and look at the other output. Each pair moves it by a different amount: a pair with big jumps to get close, a pair with small steps to hit the target.
7. Close, but it never hits? Set a BIG box to 0 (trade its clicks away). Whatever it is multiplied with then stops moving that output, and you have a box that moves only one of the two. Works in about 1 of 4 puzzles.

A box can be small for one output and BIG for the other. Choose its digit for the output where it is BIG.

## What you see and what to do

| You see | Do this |
|---|---|
| Every click adds the same amount | just count the clicks to the target |
| The jumps get bigger with every click | the box is squared: small changes only |
| A box does nothing | another BIG box is at 0: raise that one first |
| The output is huge, the target is small | try a 0 in a BIG box (often right, not always) |
| The number is close, but no small box can fix it | wrong combination: change a BIG box |

## The security door of the lab (sleeping gas)
The gas starts when you start to hack. According to a guide from January 2025 a full oxygen tank lasts a little over 100 seconds there, and you can carry three. Not checked in the current game.

| Full tanks | Time | Meaning |
|---|---|---|
| 1 | about 1:40 | enough for a quick Level 3 hack, not for a bad one |
| 2 | about 3:20 | the safe choice: after the second bypass (2:20) you can still sweep |
| 3 | about 5:00 | plenty |

1. Until 1:00 hack normally. 2. First bypass: finish it. 3. Not solved at 2:20: stop thinking and sweep. 4. Leave before the oxygen is gone: the door keeps its solution, write down what you know and come back.

Practice it with "Gas door" in `practice.html`. The slowest of ten times counts, not the best one.

## Always
- Left click +1, right click -1. From 0, one right click gives 9.
- You only hack each object once: after that it stays hacked for the rest of the game.
- Write a solution down only if you have to close the hack before you can enter it. It still works when you open the same object again, until the next game.

## Example for Way 2 (Level 4, targets -24 and 26)
A, B are the left boxes, C, D, E the bottom row. Top: A, D, E are BIG, B and C small. Bottom: A, B, C are BIG, D and E small.

1. Top, BIG boxes: A = 5, D = 2, E = 2 gives -23. Close to -24.
2. Bottom: D and E cancel out. B one higher than C gives 26. Green.
3. That step also moves the top from -23 to -24. Green.

---
*This guide was written with the help of AI (Claude by Anthropic) from hacks that were played for real. It can contain mistakes.*
