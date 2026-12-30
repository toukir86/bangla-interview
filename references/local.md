# Local use

Use Python 3.10 or newer. Run from the extracted bangla-interview directory. Choose a private, non-synced project folder for input and output. The commands below use fictional paths.

## Text preparation

    python scripts/interview.py "D:/Private/I01.md" "D:/Private/I01.csv"

No dependencies for UTF-8 text. Recognizes common Bangla and English speaker prefixes followed by a colon. Unlabelled paragraphs get UNKNOWN. Exported chat histories need manual session separation. This command creates a translation worksheet. To translate text, use the skill with approved de-identified material or a bilingual reviewer.

## Audio preparation

Set up dependencies and download a trusted multilingual faster-whisper model before handling any interview. The following commands require internet for setup only. Choose a larger multilingual model when local resources permit. Do not use English-only models.

    python -m pip install faster-whisper==1.2.1 av==16.1.0 sherpa-onnx==2.0.4
    python -c "from faster_whisper.utils import download_model; print(download_model('small', output_dir='D:/Models/whisper-small'))"

Then disconnect if required by the project and run locally.

    python scripts/interview.py "D:/Private/I01.wav" "D:/Private/I01.csv" --model "D:/Models/whisper-small" --english

Omit --english for Bangla only. English is generated directly from each audio slice, independently of the Bangla text. Boundaries can cut off words. Check both against the recording. Diarization is enabled by the additional option below. Speaker labels do not anonymize transcript content. For long recordings allow memory for decoded audio. The helper never replaces an existing file. CSV rows may contain sensitive information. Import as UTF-8 text in a local spreadsheet and keep numbers and timestamps as text. Formula-like text receives a protective apostrophe.

## Speaker setup

Download the two model files linked by the [sherpa-onnx example](https://github.com/k2-fsa/sherpa-onnx/blob/master/python-api-examples/offline-speaker-diarization.py) before working offline. Respect each model's own terms. Use a separate local folder such as D:/Models/voices.

1. Extract model.onnx from [segmentation](https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-segmentation-models/sherpa-onnx-pyannote-segmentation-3-0.tar.bz2) as segment.onnx.
2. Save [speaker embeddings](https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-recongition-models/3dspeaker_speech_eres2net_base_sv_zh-cn_3dspeaker_16k.onnx) as voice.onnx.
3. Run the complete command below with a new output filename.

    python scripts/interview.py "D:/Private/I01.wav" "D:/Private/review.csv" --model "D:/Models/whisper-small" --diarize "D:/Models/voices" --english

The engine estimates the number of voices. Add --speakers 2 only for a known two-person interview. Labels restart for each file. Review any UNKNOWN, short fragments and shifts in speaker. The engine may miss overlap, combine speakers or split one voice into several. It cannot separate simultaneous speech into individual audio tracks. Do not link voices across interviews.

On Windows with the optional local launcher installed, run the following in PowerShell. This launcher is specific to a configured workstation.

    & "$env:LOCALAPPDATA\BanglaInterview\run.ps1" "D:/Private/I01.wav" "D:/Private/draft.csv"

Models and Python dependencies are separate from the shareable archive.

The Windows launcher uses -English to request experimental audio translation and -Speakers 2 for two known speakers. English is withheld on missing Bangla letters, short clips and certain low confidence or ambiguous segments. These checks do not catch every hallucination. Always compare both columns with the audio. Never treat automatic output as a verified quotation.

## Voice timeline only

    python scripts/interview.py "D:/Private/I01.wav" "D:/Private/timeline.csv" --diarize "D:/Models/voices" --timeline

This mode skips Whisper inference. Use -Timeline on the configured Windows launcher. Empty text columns are intentional. The same speaker can have several intervals. Simultaneous speakers may have overlapping timestamps.
