# English Journey · Voice Lab

This is an isolated experiment. It does not change the English Journey application.

## What this first version does

- Runs locally on an Apple Silicon Mac using MLX Audio.
- Lets you audition the eight British English Kokoro preset voices.
- Uses the same short sample sentence for fair comparisons.
- Saves generated WAV files locally so you can replay them.
- Does not call a paid speech API.

## Mac requirements

- Apple Silicon Mac (the target machine is Mac mini M4, 16 GB).
- macOS and Python 3.12.
- Internet access for the first installation and model download.

The first launch installs the local environment and downloads the model. This can take a while. Later launches reuse the installation and cached model.

## Start

Double-click **启动试音室.command** in Finder. If macOS asks for confirmation, choose Open. A browser tab will open automatically.

If macOS blocks the file, right-click it, choose Open, and confirm.

## First-round scope

The first round uses Kokoro-82M through MLX Audio. Its British presets are candidates only; names such as `bf_emma` do not mean they are the final English Journey character voice. We will decide by listening.

Other engines (for example CosyVoice / Qwen3-TTS / MOSS-TTS-Nano) will be added only after checking Mac compatibility and the licences for both model weights and any redistributed audio assets.

## Privacy

Generation runs on this Mac. The app does not upload your text or generated audio to a voice service. The first setup downloads open model files from their publisher.

## Troubleshooting

Keep the Terminal window open while the lab is running. If installation or generation fails, copy the final error text and send it to the project maintainer. Do not delete the environment folder before checking the error.
