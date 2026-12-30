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
- Homebrew is recommended so the launcher can install the Kokoro pronunciation helper automatically.

The first launch installs an isolated Python environment and downloads the pronunciation resources. The first voice generation downloads the model and can take a while. Later launches reuse the installation and cached model.

## Start

The launcher is **启动试音室.command**. On a Mac where Finder allows it, double-click the file. If macOS does not run it, open Terminal, type `zsh ` (include the trailing space), drag **启动试音室.command** from Finder into the Terminal window, then press Return. This does not require you to edit code.

Keep the Terminal window open while the lab is running. Closing it stops the lab.

## First-round scope

The first round uses Kokoro-82M through MLX Audio. Its British presets are candidates only; names such as `bf_emma` do not mean they are the final English Journey character voice. We will decide by listening.

Other engines (for example CosyVoice / Qwen3-TTS / MOSS-TTS-Nano) will be added only after checking Mac compatibility and the licences for both model weights and any redistributed audio assets.

## Privacy

Generation runs on this Mac. The app does not upload your text or generated audio to a voice service. The first setup downloads open model files and pronunciation resources from their publishers.

## Troubleshooting

If installation or generation fails, copy the final error text and send it to the project maintainer. Do not delete the environment folder before checking the error.
