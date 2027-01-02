# Local use

Use Python 3.10 or newer. Run from the extracted bangla-interview directory. Choose a private, non-synced project folder for input and output. The commands below use fictional paths.

## Text preparation

    python scripts/interview.py "D:/Private/I01.md" "D:/Private/I01.csv"

No dependencies for UTF-8 text. Recognizes common Bangla and English speaker prefixes followed by a colon. Unlabelled paragraphs get UNKNOWN. Exported chat histories need manual session separation. This command creates a translation worksheet. To translate text, use the skill with approved de-identified material or a bilingual reviewer.

## Audio preparation

For offline research, install dependencies and download model files before working with confidential material. Respect each model's terms.

    python -m pip install faster-whisper==1.2.1 av==16.1.0 sherpa-onnx==2.0.4

Use the [Bengali regional Whisper Medium conversion](https://huggingface.co/IamSanjid/tugstugi_bengaliai-regional-asr_whisper-medium-ct2) in D:/Models/regional. For optional English drafts use [NLLB-200 distilled 600M int8](https://huggingface.co/JustFrederik/nllb-200-distilled-600M-ct2-int8) in D:/Models/nllb with tokenizer.json from [Meta](https://huggingface.co/facebook/nllb-200-distilled-600M). NLLB is for noncommercial research under CC BY-NC 4.0 and unsuitable for production. No weights are bundled.

    python scripts/interview.py input.wav draft.csv --model D:/Models/regional
    python scripts/interview.py corrected.txt bilingual.csv --english --translation-model D:/Models/nllb

On a configured Windows installation run these in PowerShell using private paths.

    & "$HOME/AppData/Local/BanglaInterview/run.ps1" input.wav draft.csv -Speakers 2
    & "$HOME/AppData/Local/BanglaInterview/run.ps1" corrected.txt bilingual.csv -English

For the second pass use one speaker-labelled paragraph per turn, such as P1 or P2 followed by a colon. Preserve the original CSV separately as the text pass generates fresh IDs without timestamps. Audio also accepts -English to translate directly from the draft transcript. Compare both columns with the recording. Speech detection can miss turns. Intervals over nine seconds are split and may cut words. Keep all CSVs private.

## Speaker labels

Download the two model files linked by the [sherpa-onnx example](https://github.com/k2-fsa/sherpa-onnx/blob/master/python-api-examples/offline-speaker-diarization.py) before working offline. Respect each model's own terms. Use a separate local folder such as D:/Models/voices.

1. Extract model.onnx from [segmentation](https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-segmentation-models/sherpa-onnx-pyannote-segmentation-3-0.tar.bz2) as segment.onnx.
2. Save [speaker embeddings](https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-recongition-models/3dspeaker_speech_eres2net_base_sv_zh-cn_3dspeaker_16k.onnx) as voice.onnx.
3. Run the complete command below with a new output filename.

    python scripts/interview.py "D:/Private/I01.wav" "D:/Private/review.csv" --model "D:/Models/regional" --diarize "D:/Models/voices" --english --translation-model D:/Models/nllb

The engine estimates the number of voices. Add --speakers 2 only for a known two-person interview. Labels restart for each file. Review any UNKNOWN, short fragments and shifts in speaker. The engine may miss overlap, combine speakers or split one voice into several. It cannot separate simultaneous speech into individual audio tracks. Do not link voices across interviews.

On Windows with the optional local launcher installed, run the following in PowerShell. This launcher is specific to a configured workstation.

    & "$env:LOCALAPPDATA\BanglaInterview\run.ps1" "D:/Private/I01.wav" "D:/Private/draft.csv"

Models and Python dependencies are separate from the shareable archive.

The Windows launcher uses -English to request experimental text translation and -Speakers 2 for two known speakers. English is withheld on missing Bangla letters, short clips and certain low confidence or ambiguous segments. These checks do not catch every hallucination. Always compare both columns with the audio. Never treat automatic output as a verified quotation.

## Voice timeline only

    python scripts/interview.py "D:/Private/I01.wav" "D:/Private/timeline.csv" --diarize "D:/Models/voices" --timeline

This mode skips Whisper inference. Use -Timeline on the configured Windows launcher. Empty text columns are intentional. The same speaker can have several intervals. Simultaneous speakers may have overlapping timestamps.


## Optional Bengali cross-check

Add -CrossCheck to the configured Windows launcher if available or --tiny-check PATH to audio transcription. Requires Node.js on PATH and a separate folder containing web/tinyasr.wasm, models/bn.tzf.gz and models/silero_vad.onnx.gz saved by basename from [TinyASR](https://github.com/dkaraush/tinyasr/tree/82df8aaa266baacd80f54f80459028dd24e55b31) by dkaraush (Apache 2.0). Keep the compressed files intact. No runtime or weights are in the ZIP.

From the project root with local model paths, run

    python scripts/interview.py input.wav review.csv --model D:/Models/regional --diarize D:/Models/voices --tiny-check D:/Models/tinybn

Check that D:/Models/tinybn contains bn.tzf.gz, silero_vad.onnx.gz and tinyasr.wasm. Node.js must be on PATH. Review [the synthetic comparison](../REGIONAL.md) before using this option. The extra column appears only with this switch.

Both engines use identical speaker intervals. TinyASR runs locally with beam 4. The extra tinyasr_bn column is for review only. Comparison ignores punctuation, case and extra whitespace. Verify even matching results. It cannot recover missed speaker intervals. Correct the primary transcript before translating. Omit the switch for standard operation.

In 12 fictional clips TinyASR returned eight transcripts. Overall word error was 54.2% versus regional Whisper at 43.8%. It did better on two topics but missed every paper flower turn. These synthetic examples cannot establish field accuracy.
