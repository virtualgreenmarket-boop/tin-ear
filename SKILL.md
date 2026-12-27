---
name: tin-ear
description: Listen to sound files you cannot hear. Use to check, name, compare or fix sound effects, music loops, voice clips or recordings, and before saying that a sound is good or finished.
---
# Tin Ear
You cannot hear. This skill gives you three substitutes: a model that names what a sound is, measurements, and a picture of the sound. Together they catch most bad sounds. They do not replace a person's taste.

## Set up (once for each machine)
`pip install ai-edge-litert soundfile pyloudnorm librosa scipy matplotlib` (in a sandbox add `--break-system-packages`). The model is in `model/`, so nothing else is downloaded and no sound leaves the machine.

## Listen
```
python3 scripts/ear.py FILES... --expect expect.csv --sheet sheet.png --json result.json
```
1. **Write what you expect first**, before you see a result. One line for each kind of sound: `cat_purr;Purr`. The part before `;` is the start of the file name, the first line that matches wins, classes are separated by `|`. Find class names with `--classes water`.
2. **Run it.** Each file gets a verdict:
   - `GOOD`: the model hears what you wanted.
   - `WRONG`: the model clearly hears something else. Fix or replace the file.
   - `UNSURE`: no answer. Not a pass. Look at the picture and ask a person.
3. **Look at the sheet** with your image reader. Real sounds are irregular. Equal stripes, perfectly straight lines or an even block of noise look made by a machine.
4. **Timing:** add `--timeline` to get the start and end of each loud moment and what it is. Use it to match a sound with an animation, a cut or a list of descriptions. Give the times from this output, never from memory.
5. **Music and loops:** add `--music` for tempo and key. For a loop, `seam_jump` should be under 0.05 and `seam_db` between -2 and 2; `ENDS LOUD` is right for a loop and wrong for a single sound.

## Read the numbers
| Field | Meaning | Usual aim |
|---|---|---|
| `clipped` | samples at the limit | 0 |
| `peak` | highest point | under 0.9 |
| `lufs` | how loud it feels | files of the same kind within 3 of each other |
| `phone_share` | part of the energy above 300 Hz | above 0.5 if it must work on a phone speaker |
| `lead_silence` | seconds before the sound starts | under 0.03 for a button or a hit |

For a whole game mix on a phone, PlayStation's published guide for portable devices is -18 LUFS, plus or minus 2, with peaks under -1 dBTP. That is for the mix, not for single files.

## How far to trust it
Measured on 500 real recordings from 50 kinds of sound (ESC-50, 10 of each, class names chosen before the run):

| We gave it | GOOD | UNSURE | WRONG |
|---|---|---|---|
| the right name | 68 % | 27 % | 5 % |
| a wrong name (1,500 tries) | 0.5 % | 34 % | 65 % |

- **`GOOD` can be trusted.** It is almost never given to the wrong thing.
- **`WRONG` is a strong warning, not proof:** 1 real recording in 20 gets it.
- **It hears these well** (9 or 10 of 10): dog, hen, rooster, crow, frog, sheep, cow, small birds, snoring, breaking glass, church bells, engine, train, siren, thunder, fireworks, sea waves, pouring water, toilet flush, typing.
- **It is nearly deaf to these** (0 to 3 of 10): wind, creaking wood, airplane, opening a can, sipping, ticking clock, washing machine, laughing, brushing teeth, mouse click, crackling fire, helicopter. For these `UNSURE` means nothing: use the picture, a reference recording and a person.
- Scores are not probabilities. 0.4 for one class and 0.4 for another do not mean the same.
- The general classes (Sound effect, Music, Silence, Noise) say little. `Synthesizer` for something that should be natural is a strong hint that it sounds artificial.
- It cannot judge if a sound is pleasant, funny, tiring or fits a style.

## Fix loop
Change one thing, listen again, keep the better version, at most 5 rounds for each sound. Do not tune a sound only to win the score: check the picture too. If an animal, a voice, water or cloth is still wrong after that, stop making it and find a real recording with a free licence (CC0 is the simplest). Write source and licence next to every file.

## Report
Say plainly: "I cannot hear this. A model heard X, and the measurements are Y." Give the number of good, unsure and wrong files, name the worst ones, and send the person a short listening file with the ones that need a human ear. Never write "sounds great".

For stronger tools (describing a sound in words, comparing with a text, speech to text) read `references/other-tools.md`.
