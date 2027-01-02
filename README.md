# Bangla Interview · বাংলা সাক্ষাৎকার

**Research preview 1.2.0** · [Download skill ZIP](https://raw.githubusercontent.com/toukir86/bangla-interview/v1.2.0/bangla-interview.zip) · [Local setup](references/local.md) · [Field guide](references/field-guide.md)

Prepare timestamped Bangla interview drafts, cluster recurring voices and review optional English translations. Built for qualitative researchers using Claude Code and Codex.

> **Treat every row as unverified.** Tests with synthetic Bengali voices showed that Whisper can invent unrelated sentences or transliterate speech incorrectly. Review every turn against the original recording with a bilingual researcher. Avoid automated coding or quoting from unchecked drafts.

## New in 1.2.0 · Compare two Bangla readings

Run an independent local [TinyASR](https://github.com/dkaraush/tinyasr) pass alongside regional Whisper. The optional extra column shows exactly what the second model heard. Flags call out different wording and empty results. Listen to the corresponding audio before choosing either reading. English drafts use Whisper alone. To translate a correction, run the text pass on the reviewed transcript.

[Regional wording test](REGIONAL.md) covers 24 invented turns across six settings. One synthetic voice reads all scripts. No native accent validation is implied. [Setup and commands](references/local.md) cover the separate Node.js runtime and Bengali assets.

## Changes in 1.1.0

Use Bengali regional Whisper Medium for Bangla. Review the transcript before translating it locally with Meta NLLB-200 distilled 600M. The English pass now accepts corrected speaker-labelled text. For audio, add both `--english` and `--translation-model PATH_TO_NLLB`. NLLB is for noncommercial research only. See [model sources and installation](references/local.md).

On 12 fictional turns, character error fell from 99.2% to 17.4%. Word error remained 43.8%. Review every turn before quoting. [Read the comparison and limitations](BENCHMARK.md).

## Fictional interview · illustrative review target

| Voice | বাংলা | English |
|---|---|---|
| SPK01 | ছুটির দিনে কী করেন? | What do you do on your days off? |
| SPK02 | কাগজের ফুল বানাই। | I make paper flowers. |
| SPK01 | কার কাছে শিখেছেন? | Who taught you? |
| SPK02 | আমার বড় বোন। | My elder sister. |

These are hand-written examples. No participant data is distributed. Labels apply within one recording. They cannot tell you who someone is. Gaps, unclear transitions or detected overlapping voices can produce UNKNOWN. Review missed speech and speaker switches manually.

## Install for all projects

Use the command for your assistant in a shell with Git. Choose a fresh destination.

```sh
git clone https://github.com/toukir86/bangla-interview.git ~/.agents/skills/bangla-interview
git clone https://github.com/toukir86/bangla-interview.git ~/.claude/skills/bangla-interview
```

Start a fresh session. Use `$bangla-interview` in Codex or `/bangla-interview` in Claude Code. Text preparation uses Python 3.10+. For audio, install the dependencies and models in the [setup guide](references/local.md). The ZIP alone does not install a speech engine.

## Speaker timeline

Use `--timeline --diarize PATH_TO_VOICE_MODELS` to obtain speaker intervals independently of transcript quality. This mode leaves both text columns blank. [See commands](references/local.md).

## Private workflow

Run the Python helper outside cloud chat for restricted data. Use project-approved local storage. Never put interviews, voice samples, notes, de-identification keys or CSV outputs in a repository or issue. Voice labels do not remove identifying details from speech. No recording is needed to run the tests.

## Validation and contributions

Run `python check.py` for offline checks on fictional speech boundaries, missing labels, translation safeguards, Bengali text, timestamps and ZIP integrity. These tests do not measure transcription accuracy. Report bugs using invented examples only. For package changes run `python check.py --build` and review the twelve files in the ZIP.

## Citation (all-versions DOI)

Noor, S. T. A. (2027). *Bangla Interview: Speaker diarization and bilingual drafts for qualitative research* (Version 1.2.0) [Computer software]. Zenodo. [https://doi.org/10.5281/zenodo.25787517](https://doi.org/10.5281/zenodo.25787517)

## Credits

Developed by Syed Toukir Ahmed Noor. [CC BY 4.0](LICENSE.md). Independent project using [faster-whisper](https://github.com/SYSTRAN/faster-whisper) and [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx). External models and libraries retain their own licenses.
