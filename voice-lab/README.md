# English Journey · Voice Lab

这是独立的声音实验工具，不修改 English Journey 正式应用。

## 这版能做什么

- 在 Apple Silicon Mac（包括 M4）本机运行 MLX Audio。
- 试听 8 个 Kokoro 英式英语预设声音。
- 每个候选使用相同台词，方便比较。
- 把生成的 WAV 音频保存在本机的「试听音频」文件夹。
- 不调用收费语音 API。

## 首次运行需要什么

- Apple Silicon Mac（目标设备：Mac mini M4 / 16GB）。
- Python 3.11 或 3.12。
- 首次安装和下载模型时需要互联网连接。

启动器会自动创建独立 Python 环境并安装组件，不会改动 English Journey 正式项目的依赖。第一次安装和模型下载可能需要一些时间。

## 如何启动

在 Finder 中双击 **启动试音室.command**。如果 macOS 阻止打开，可在 Finder 中右键该文件，选择「打开」，再确认一次。

启动后会打开本机浏览器页面。保持弹出的终端窗口运行；关闭该窗口即可停止试音室。

## 第一轮候选

当前先使用 Kokoro-82M 的英式预设音色：

- 女声：bf_alice、bf_emma、bf_isabella、bf_lily
- 男声：bm_daniel、bm_fable、bm_george、bm_lewis

这些只是试听候选，不是最终的 Emma / Leon 声音。声音质量、稳定性和模型/音频分发许可都需要继续核验。

## 隐私与费用

文字转语音在这台 Mac 本机执行，不会把试听文本或生成音频发送给收费语音 API。首次安装会从公开模型仓库下载模型文件。

## 出错时

如果页面显示错误，展开「查看技术信息」，把里面的文字或终端窗口截图发给项目维护者即可。不要自行删除 .venv 或模型缓存。
