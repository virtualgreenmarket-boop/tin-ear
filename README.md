# Tin Ear

**Your AI agent makes sounds it has never heard. This lets it check.**

We asked an agent to make sound effects for a game. It wrote the code, measured the levels and said they were done. Then we gave it this skill, and it found out what they really sounded like:

| File | What we wanted | What the model heard | Verdict |
|---|---|---|---|
| `coin.wav` | a coin | glass, chink, clink | GOOD |
| `campfire.wav` | a campfire | fire, crackle | GOOD |
| `cat_purr.wav` | a cat | **a synthesizer** | WRONG |
| `bird_wings.wav` | a small bird taking off | **a gunshot** | WRONG |

![Pictures of the four sounds](examples/sheet.png)

The four files are in `examples/`. Listen for yourself.

## What it does
- **Names** each sound with Google's YAMNet, 521 classes. The model is included: 4 MB, no internet, no account, no GPU.
- **Judges** it against what you expected: `GOOD`, `UNSURE` or `WRONG`. Like a unit test, for sound.
- **Measures** loudness, clipping, loop seams, silence at the start, and how much is left on a phone speaker.
- **Times** every loud moment, so a sound can be matched with an animation.
- **Draws** a sheet of spectrograms that the agent can look at.
- **Teaches the agent to be honest:** it must say that it cannot hear, and which files need a human ear.

## Install
Copy this folder to your agent's skills folder, for example `~/.claude/skills/tin-ear`, then:
```
pip install ai-edge-litert soundfile pyloudnorm librosa scipy matplotlib
python3 scripts/ear.py examples/*.wav --expect examples/expect.csv --sheet sheet.png
```
Then ask your agent: *"Check all the sounds in this folder and tell me which ones are bad."* The script also works alone, without an agent.

## How good is it
Tested on 500 real recordings of 50 kinds ([ESC-50](https://github.com/karolpiczak/ESC-50)):

| We gave it | GOOD | UNSURE | WRONG |
|---|---|---|---|
| the right name | 68 % | 27 % | 5 % |
| a wrong name | 0.5 % | 34 % | 65 % |

So a `GOOD` is worth a lot, and an `UNSURE` needs a person. It is weak on wind, creaks, clicks and ticking. It cannot tell you if a sound is beautiful. That is still your job.

## Need more?
[earshot](https://github.com/Leonxlnx/earshot) is much bigger: it also makes sounds, understands free descriptions and tells real from synthetic, with about 1.1 GB of models. Tin Ear is the 4 MB version for a quick check, offline.

## Licence
Code, text and example sounds: MIT. The model and class list in `model/` are Google's YAMNet, Apache-2.0, see `model/LICENSE-Apache-2.0.txt` and `model/NOTICE.txt`.
