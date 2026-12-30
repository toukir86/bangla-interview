# Fictional interview comparison · v1.1.0

Three invented conversations used four turns each. The first two used a single synthetic Bangla voice. The paper flower conversation used two synthetic voices. No participant data was used. Only aggregate scores are distributed.

| Fictional topic | Bangla character error % | Bangla word error % | English character F2 | English F2 from reference Bangla |
|---|---:|---:|---:|---:|
| Reading | 100.9 → 6.4 | 117.4 → 21.7 | 15.1 → 54.5 | 84.5 |
| Garden | 89.9 → 11.4 | 103.3 → 36.7 | 28.1 → 42.2 | 51.4 |
| Paper flowers | 105.1 → 27.4 | 114.0 → 60.5 | 8.3 → 33.8 | 76.5 |
| All turns | 99.2 → 17.4 | 111.5 → 43.8 | 15.4 → 41.2 | 70.7 |

Arrows compare Whisper Small with Bengali regional Whisper Medium. English compares direct Small audio translation with NLLB translation of the regional transcript. The final column isolates NLLB using the original fictional script. All conditions returned 12 nonempty outputs.

## How to interpret the scores

Both speech models received identical pre-cut clips at 16 kHz, CPU int8, beam size 1, maximum length 340, Bengali language and no timestamps. The comparison measures raw models before review filters. It does not measure complete software versions or speaker accuracy.

After NFC normalization, case folding, punctuation removal and whitespace normalization, error rates divide total edit distance by reference length in Unicode characters including spaces or whitespace-delimited words. Lower is better. Insertions can push errors above 100%. English similarity averages corpus character F2 for orders 1–6 without spaces on a 0–100 scale. Higher means greater overlap with one reference translation. It cannot establish meaning or factual accuracy.

## What went wrong

In a separate continuous recording, the system assigned the four alternating turns to two speakers in the expected order, yet translated a paper flower answer as sending colourful hippos. Even with reference Bangla, the translator confused guava with pear. Check the audio, speaker changes, omitted speech, numbers, negation and relationships. No real-world performance estimate follows from these synthetic examples.
