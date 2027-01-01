# English Journey 第三方组件登记表

> 本文件记录已经确认的第三方组件及其许可核查状态。它不是完整 SBOM，也不替代各组件随附的 LICENSE、NOTICE、版权声明或法律审查。新增依赖、模型、字体、图片、音频和数据集时，应同步更新本表。

## OpenPronounce

| 项目 | 登记内容 |
|---|---|
| 组件 | OpenPronounce |
| 用途 | 本地英语音素级发音评估 |
| 使用版本 | 1.1.0（安装脚本固定版本） |
| 上游仓库 | https://github.com/OpenPronounce/OpenPronounce |
| 发布标签 | v1.1.0 |
| 上游发布 commit | `bd51333cebb9e7eb791bce45b710e520ca97e690` |
| PyPI 包 | https://pypi.org/project/openpronounce/1.1.0/ |
| PyPI wheel SHA-256 | `10eb00eeb94a3f0050619414f6bfc9160205f8bee83013ace723719ff830dd80` |
| SPDX 标识 | AGPL-3.0-or-later（以实际发行包内许可证文件为准） |
| 安装方式 | `scripts/setup_local_pronunciation.sh` 安装到 `backend/.local/openpronounce-venv` 独立虚拟环境 |
| 模型缓存 | `backend/.local/openpronounce-hf` |
| 指定音素模型 | `OpenPronounce/wav2vec2-base-phones-en` |
| 运行方式 | 本地 CLI 子进程，`--fast --json`，CPU |
| 运行时网络 | `--fast` 跳过合成参考音频；模型完成首次下载并设置离线标记后，分析可使用本地缓存 |
| 当前状态 | 版本与 PyPI wheel 来源已记录；本机安装、模型文件许可证/哈希和实机效果待验证 |

### 使用与隐私说明

- Whisper.cpp 在 English Journey 中负责语音转写；OpenPronounce 当前通过独立 CLI 负责音素级发音分析。
- 当前调用使用 `--fast`。OpenPronounce 官方说明该模式跳过词语转写、合成参考音频和韵律曲线，因此不会触发默认 gTTS 对句子文本的首次外发请求。
- 首次安装仍需下载 Python 包和模型。安装完成后，服务通过 `HF_HUB_OFFLINE=1` 使用缓存模型；不能把首次下载描述为完全离线。
- 当前使用 CPU，避免未经验证地切换到 MPS。Mac mini M4 上的耗时、内存占用和音质效果仍需实测。
- OpenPronounce 官方说明代码和随附模型使用 AGPL-3.0；但实际使用的模型文件应通过 `openpronounce --models` 和模型卡逐项核验，保存输出、模型版本及文件哈希。
- 如果未来启用完整分析模式，必须重新评估默认 gTTS 网络请求；如要保持本地运行，应配置并审查离线 TTS 方案及其独立许可证。

### 合规待办

- [ ] 在目标 Mac 安装后保存 `openpronounce --models` 完整输出。
- [ ] 记录实际模型仓库 revision、文件名、SHA-256 和模型卡许可证。
- [ ] 保存安装包及上游许可证文本的归档副本。
- [ ] 评估 AGPL 对 English Journey 整体源代码、网络服务和未来分发方式的影响。
- [ ] 确定项目整体许可证，并补齐对应版权声明、许可证文件和源代码提供流程。
- [ ] 每次升级版本或模型时重新核对许可证、变更记录和哈希。

## 其他运行时组件

Whisper.cpp、FFmpeg、Python 依赖、浏览器端依赖以及未来可能使用的语音模型/声音包，均应单独登记其版本、来源、许可证、修改情况和分发方式。本文件当前尚未完成这些组件的完整许可证审查，不应据此宣称项目已经完成全部第三方合规审计。


## Kokoro ONNX local character speech

| 项目 | 登记内容 |
|---|---|
| 组件 | kokoro-onnx |
| 用途 | Leon、Emma、Venus、Clara 四位角色的本地英式英语神经语音 |
| 包来源 | https://pypi.org/project/kokoro-onnx/ |
| 上游仓库 | https://github.com/thewh1teagle/kokoro-onnx |
| Python 包许可证 | MIT（以安装版本内的 LICENSE 为准） |
| 模型与声音包 | Kokoro-82M ONNX 模型及 voices 文件；上游标注 Apache-2.0 |
| 运行模型 | INT8 `kokoro-v1.0.int8.onnx` 与 `voices-v1.0.bin` |
| 下载来源 | 上游 `model-files-v1.1` release |
| 角色音色 | Leon `bm_lewis`；Emma `bf_emma`；Venus `bf_isabella`；Clara `bf_alice` |
| 安装方式 | `backend/scripts/install_local_tts.sh`；安装至项目 Python 环境，模型保存在 `backend/.local/tts` |
| 运行方式 | FastAPI 本地进程通过 ONNX Runtime 推理，输出 WAV；不调用付费云端 TTS |
| 传输边界 | 对话文本只发送到本机 English Journey 后端；首次安装需要从上游下载软件和模型 |
| 当前状态 | 适配器、API、前端调用和一次性安装脚本已提交；M4 实际安装、声音试听、性能与许可证归档待验收 |

### 角色语音与限制

- 四个声音均为预训练的公开声音包，不是对真人或用户声音进行克隆。
- 四个音色均使用英式英语；通过固定音色、语速和角色文案表现性格差异。
- `kokoro-onnx` 的依赖链包含 espeak-ng / phonemizer 等组件，应保留各自随包许可证；上游登记包含 GPL-3.0 组件。
- 不能把“模型文件已下载”或“API 已接入”描述为“Mac 上已经安装并通过试听”。目标设备安装和听感验收仍是独立步骤。
