# Scherzo Nero · V21

252 BPM · 4/4 拍 · 152 小节 · 约 2 分 25 秒

![Afterimage 黑白双琴](02_MV/checks/bridge.jpg)

[工程说明](00_打开说明.md) · [音乐母带和 MIDI](01_Music/Delivery/) · [18 轨混音素材](01_Music/Stems/) · [FL Studio 工程](03_FL_Studio/) · [Afterimage 成片](02_MV/Delivery/) · [MV 源码](02_MV/src/)

## 下载完整工程

仓库用 Git LFS 保存视频、母带、分轨和部分素材。在装有 Git 和 Git LFS 的环境里执行以下命令。

```sh
git lfs install
git clone https://github.com/yc27907/Scherzo_Nero.git
cd Scherzo_Nero
git lfs pull
python -B 05_Verification/check_public.py
```

最后一条命令使用 Python 3.12 对照归档清单校验公开版的 166 个工程文件。清单本身和 GitHub 辅助文件另计。

## 复现正式母带

公开版包含完整曲目、18 条分轨、间奏的钢琴、弦乐和低音音轨，以及 FL Studio 工程。可用以下命令在临时目录中从 FLP 重新提取 218 个音符，生成两份 MIDI，再用已渲染的间奏声部重建 WAV 并逐字节核对。测试环境为 Windows 和 Python 3.12。

```sh
python -m pip install -r 01_Music/requirements.txt
python -B 05_Verification/check_public.py --rebuild
```

本地归档中的 FL Studio 原厂单音库、另行下载的第三方原始采样库及包含个人电脑路径的旧脚本备份未随公开版分发。上面的重建流程不读取这些文件。修改间奏音色或从音符重新合成时，需要自行准备相应的音源。`00_打开说明.md` 记录完整本地归档的操作方法，公开仓库的下载和验证以本页为准。

## 版本说明

正式母带为 `01_Music/Delivery/33_V21_HYPERDRIVE.wav`。Afterimage 无人物版 MV 使用同一份音源，包含 4K 和 1080p 两个 60 fps 版本。

FL Studio 工程保留原始编排和修改后的 Pattern 183。V21 成品还经过脚本混音、间奏替换和母带处理。复现时请保留 `04_Assets` 下的依赖文件。详细步骤见 [工程说明](00_打开说明.md) 与 [MV 渲染说明](02_MV/src/README.md)。
