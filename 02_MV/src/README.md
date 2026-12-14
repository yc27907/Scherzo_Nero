# SCHERZO NERO
## Afterimage · 余像

黑琴在水上独奏，白色的倒影慢半拍回应。倒影移到对面，白琴从水中升起。两架琴分奏一段旋律，指针转过一圈，黑琴沉入水中。最后，白琴映出黑色的倒影。

全片采用程序生成的三维场景。人物、对白和旧版的独立插叙已去掉。Afterimage 是本次剪辑的副标题，曲名仍为 Scherzo Nero。

### 成片

| 文件 | 规格 |
|---|---|
| `Scherzo_Nero_4K.mp4` | 3840 × 2160，60 fps，8,686 帧 |
| `Scherzo_Nero_1080p.mp4` | 1920 × 1080，60 fps，8,686 帧 |
| `Scherzo_Nero_61s-99s.mp4` | 1920 × 1080，60 fps，正片约 1:01 至 1:39 的连续片段，首尾淡入淡出 |

完整音轨取自 V21 的 `33_V21_HYPERDRIVE.wav`，44.1 kHz 双声道，24 位，时长约 144.762 秒。两版正片均为 H.264 视频与 AAC 立体声。两个琴声部的分配、倒影的延时和水面的运动只作用于画面。音频没有重新编曲或增加音效。

### 音画关系

- **0:00 至 0:30**　黑琴独奏。白色倒影开始比琴键晚半拍动作，随后离开黑琴。
- **0:30 至 1:01**　白琴浮出水面。两架琴绕水面上的表盘转动，暖金和冰蓝两色代表各自的音符。
- **1:01 至 1:16**　镜头从全景进入键盘。约 1:02.86 起，`Pattern183_Piano.mid` 的 218 个音符参与演奏。以 MIDI 音高 65 为分界，黑琴对应低区，白琴对应高区。
- **1:16 至 1:39**　镜头由水面表盘转向玫瑰窗，再落回两琴之间。约 1:23.81 至 1:39.05 的 128 组八度音分配给两架琴，镜头跟随乐句左右移动。
- **1:39 至片尾**　琴键保持原位，黑琴的金色光点升高，随后琴身沉入水中。白琴移回中央，黑色倒影留在水面。

### 重新渲染

解压后在含 `src` 和 `media` 的目录执行下列命令。此版本在 Windows 和 Python 3.12 下使用 OpenGL 4.3、NVIDIA NVENC、系统字体 Bodoni MT 和 Baskerville。字体文件未打包。脚本会写入当前工程的 `Delivery` 和 `checks`，要保留已有导出文件可先复制工程。

```powershell
python -m pip install -r src/requirements.txt
python src/export.py sheet
python src/render.py
python src/validate.py
python src/publish.py
```

- `export.py` 输出分镜检查图。按小节抽查可执行 `python src/export.py pick 18 34 69 75 94 148`。开头为第 0 小节，秒数乘 1.05 就是小节位置。
- `render.py` 逐帧渲染 4K 版本。`validate.py` 生成 1080p 版本，检查帧数、声音和同步，输出 `checks/master_review.jpg`。`publish.py` 生成中段预览、剧照和源码压缩包。
- `direct.py` 控制机位、分镜、钢琴运动和音区分配。`instruments.py` 定义三角钢琴、琴键、弦列、制音器、琴身嵌花与管风琴。`mesh.py` 定义拱廊、窗和钟面。
- `film.py` 读谱、生成标题、调度渲染。`shaders.py` 控制水面、倒影、琴键、琴弦、玻璃与光效。`props.py` 生成粒子。
- `media/piano.npy` 保存其余钢琴事件。`media/levels.npy` 是每秒 60 次采样的音频分析缓存，换音轨时可移除缓存再运行。镜头和音符按 V21 的 252 BPM、4/4 拍、152 小节编排，换曲时需同步调整。

### 视觉参考

教堂的逆光彩窗参考 code-animation-prompts 的 O17 风格。感谢俯仰观照分享的素材索引和 XiaoyeCodes 的工具封装。场景、钢琴和动画均由本工程代码生成，未嵌入示例图、游戏角色或游戏模型。
