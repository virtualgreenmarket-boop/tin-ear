# Other ways to give an agent ears
Checked on 27 December 2026. Read the licence again before you use one in a product.

| Need | Tool | What to know |
|---|---|---|
| Name a sound, small and offline | **YAMNet** (Google, Apache-2.0), used here | 521 classes, 4 MB, runs on any CPU |
| Name a sound, more exactly | **PANNs CNN14**, **EfficientAT**, **AST** | Same AudioSet family. PANNs reports a mean average precision of about 0.43, EfficientAT about 0.48 for one model; YAMNet's own page gives 0.306. Weights are a separate download |
| "Does this sound like *a small wooden boat hitting a pier*?" | **LAION-CLAP** | Compares a sound with your own sentence, so it is not limited to a class list. The best next step when YAMNet has no fitting class. Large download, needs PyTorch |
| Talk about a sound: describe, compare, explain | **Audio Flamingo 3 / Next** (NVIDIA), **Qwen2-Audio**, hosted models with audio input | Closest to a real listener. Needs a strong GPU or a paid service. The Audio Flamingo 3 chat model card says non-commercial |
| What is said, and when | **Whisper**, **sherpa-onnx** | For voice lines: check that the words match the script |
| Loudness by the broadcast standard | **pyloudnorm** (ITU-R BS.1770), used here | |
| Tempo, key, onsets, pictures | **librosa**, used here; **Essentia** has more | Essentia is AGPL |
| Split a song into voice, drums, bass | **Demucs** | Useful before judging one part |

## Which one to choose
1. Start with this skill. It takes seconds and needs no internet.
2. Many `UNSURE`: add CLAP and write one sentence for each sound, plus two wrong sentences to compare with.
3. The question is about mood or quality: ask a person, or an audio language model if privacy and cost allow it.
4. Speech: Whisper first, then this skill for loudness and clipping.

Similar open tools: **earshot** by Leonxlnx (MIT; CLAP and AST models, about 1.1 GB; matches free descriptions, estimates real or synthetic, and makes sounds from designs learned from public domain recordings) and **galdr** (music as a listener feels it over time).

Its authors found that listening models did not predict how a person judged made sounds. Take that seriously: a score is a check for the kind of sound, never for beauty.

Test recordings: ESC-50 (CC BY-NC, for testing only, not for use in a product); AudioSet's ontology on GitHub gives a definition for each class name.

Sources: github.com/Leonxlnx/earshot, github.com/karolpiczak/ESC-50, github.com/tensorflow/models (yamnet), arxiv.org/abs/1912.10211 (PANNs), arxiv.org/abs/2211.04772 (EfficientAT), github.com/LAION-AI/CLAP, huggingface.co/nvidia/audio-flamingo-3-chat, audiokinetic.com (mastering a game, part 1).
