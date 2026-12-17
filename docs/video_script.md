# Video script

The presentation video (at most 2:20) is built from two files:

* [`slides.md`](slides.md): 8 slides, rendered to [`slides.pdf`](slides.pdf) and `slides/slide_NN.png`;
* [`narration.md`](narration.md): one spoken section per slide (301 words, about 2:09 at 150 words/min).

The narration is exported as plain text to [`elevenlabs/full_plain.txt`](elevenlabs/full_plain.txt)
for the AI voice-over. The audio is aligned to the slides with Whisper, and the slides are cut
with a 1 s pause between them.
