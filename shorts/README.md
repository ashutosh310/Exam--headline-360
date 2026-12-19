# Cloud Shorts drafts
This workflow is isolated from the website builder. One scheduled run per day around 12:47 IST, and optional manual introduction test. Standard GitHub-hosted Linux runner only; no paid APIs, keys or larger runners. No voice sample or OAuth credentials in this public repository.

The ChatGPT news task author supplies shorts/daily.json matching demo.json, with today's IST date and demo removed or false. Every news entry needs verified primary-source URLs, original narration and English on-screen summaries. No verified news means no render. Existing stale data is skipped. Do not insert private data in a public repo or artifact.

The draft renders 1080x1920 video with default Chatterbox synthetic voice (not the founder's clone), animated typography and scene-level captions. Download from Actions > latest successful run > artifact. Review accuracy, voice quality and caption timing. Artifacts on public repositories are not confidential. Retention one day to limit storage. The workflow deliberately never uploads to YouTube or publishes publicly; channel OAuth and distinct owner-approved publishing steps remain to be set up. Avoid mass-produced low-value videos; cite sources and add substantive exam-relevant analysis.

For a local offline renderer smoke test install ffmpeg, espeak-ng and Pillow, then run:
`python shorts/prepare.py --demo --test-voice` followed by
`python shorts/render_short.py --cards shorts/output/cards.json --out shorts/output/short.mp4`.
Do not publish this synthetic test. The cloud Chatterbox environment must be verified via Actions run.
