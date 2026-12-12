# 红心与月相 · 从一张插画到 2.5D 动画

[**观看三分钟教程**](https://ling99ll.github.io/hearts-and-moons-blender/#film)　·　[**下载完整工程 ZIP**](https://github.com/ling99LL/hearts-and-moons-blender/releases/download/v1.0.0/hearts-and-moons-blender.zip)　·　[1080p 成片](https://github.com/ling99LL/hearts-and-moons-blender/releases/download/v1.0.0/Hearts-and-Moons-1080p.mp4)　·　[中文字幕](https://github.com/ling99LL/hearts-and-moons-blender/releases/download/v1.0.0/zh-CN.srt)

[![红心与月相，点击观看教程](docs/images/tutorial.jpg)](https://ling99ll.github.io/hearts-and-moons-blender/)

**试试停在第 46 帧。** 皇冠和人物已经离开菱格底板，手里的小牌仍然保持直边。将浮雕深度降到零，再调回 1.08，就能分辨哪些变化来自几何视差，哪些来自照在头发和金饰上的光。

本项目使用 **Blender 5.3.1 · EEVEE**。卡牌动画为 1200 × 1600，30 fps，180 帧循环。横屏教程为 1920 × 1080，30 fps，时长 03:00，配普通话旁白和中文字幕。[交互展示页](https://ling99ll.github.io/hearts-and-moons-blender/) 可切换四张图、复制英文提示词并逐章播放。

## 先打开哪个文件

| 想做什么 | 文件 | 操作 |
| --- | --- | --- |
| 看最新动画、试灯光 | [V2.blend](https://github.com/ling99LL/hearts-and-moons-blender/releases/download/v1.0.0/V2.blend) | 四张图已内嵌。在「演示」工作区按空格，按 Z 切至渲染预览 |
| 对照原版 | [V1.blend](https://github.com/ling99LL/hearts-and-moons-blender/releases/download/v1.0.0/V1.blend) | 正交镜头，六盏灯，左右各约 7.3° |
| 重剪教程 | [完整压缩包](https://github.com/ling99LL/hearts-and-moons-blender/releases/download/v1.0.0/hearts-and-moons-blender.zip) 中的 `blender/tutorial.blend` | 先解压，保留 `editing/` 和 `illustrations/` 的相对位置。鼠标放到时间线上按 Home |
| 直接看对比 | [同步播放](https://ling99ll.github.io/hearts-and-moons-blender/#compare) · [本地视频](previews/compare.mp4) | 按「暂停在第 46 帧」检查最大右摆机位 |

工程里的「说明」工作区列出了控制项。按小键盘 0 回到相机，F12 渲染当前帧，Ctrl + F12 渲染动画到工程旁的 `renders/`。预览性能不足时，先看 [六秒循环](https://ling99ll.github.io/hearts-and-moons-blender/)。无需插件或合成语音的密钥即可打开、播放和渲染。

## 教程章节

| 时间 | 内容 | 可复查的素材 |
| --- | --- | --- |
| 00:00 | 从原画过渡到 V2 | [V2 预览](previews/V2.mp4) |
| 00:12 | 展开原画、深度、法线、粗糙度 | [四层画面](illustrations/chapter-02-210.png) |
| 00:28 | 深度变成实际浮雕 | [侧视与表面网格](editing/depth.mp4) |
| 00:48 | 单灯绕行白模 | [关法线](editing/plain.mp4) · [开法线](editing/clay.mp4) |
| 01:08 | 眼睛、宝石、金边的反光 | [统一粗糙度](editing/flat.mp4) · [分区粗糙度](editing/gloss.mp4) |
| 01:28 | 几何节点、材质和 UV 对齐 | [节点及灯位数据](editing/scene.json) |
| 01:53 | 消除手牌弯曲和月相失圆 | [修正前](editing/before.mp4) · [采样修正](scripts/motion/support.py) |
| 02:15 | 依次开启八盏灯，观察运镜 | [实际渲染](editing/lights.mp4) |
| 02:39 | 两版同步对比 | [对照画面](illustrations/chapter-09-061.png) |
| 02:54 | 仓库地址、署名和下载 | [发布文件](https://github.com/ling99LL/hearts-and-moons-blender/releases/tag/v1.0.0) |

## 一张原画与三张贴图

[![原画、深度、法线与粗糙度切换](illustrations/chapter-02-210.png)](https://ling99ll.github.io/hearts-and-moons-blender/#layers)

| 输入 | 文件像素 | 色彩空间 | 在工程中的作用 |
| --- | --- | --- | --- |
| [原画 152729589](assets/original/152729589.jpg) | 849 × 1200 | sRGB | 颜色、线稿、纸面、签名和角标 |
| [Depth](assets/maps/depth.jpg) | 3392 × 4794 | Non-Color | 白近黑远，在顶点上取样，沿局部 Z 轴置换 |
| [Normal](assets/maps/normal.jpg) | 3392 × 4794 | Non-Color | 物体空间，+X 右、+Y 上、+Z 朝向观众，产生局部明暗 |
| [Roughness](assets/maps/roughness.jpg) | 2544 × 3184 | Non-Color | 深色收窄高光，亮色让反光散开 |

项目方提供的贴图生成工具为 **Gemini Nano Banana 3**。以下三条英文提示词为按成图**补写的复现参考**。每次都上传同一张原画，分别生成三张图。重新生成后要先核对轮廓和取样坐标，尤其是手指、发梢与细边。

### 01 · [Depth Map](prompts/depth.txt)

> Based on the reference image, generate a strictly pixel-aligned grayscale monocular depth map. Preserve the exact framing, aspect ratio, silhouettes, and object proportions. White represents the closest foreground, gray represents intermediate depth, and black represents the farthest background. Keep the playing card and hand in front of the character, with the diamond-patterned background behind her. Use smooth geometric depth gradients. No ink outlines, original colors, lighting, or cast shadows.

### 02 · [Normal Map](prompts/normal.txt)

> Based on the reference image, generate a strictly pixel-aligned front-view RGB normal map. Preserve every silhouette, facial feature, hair strand, garment fold, and decorative element. Encode surface normals with positive X pointing right, positive Y pointing up, and positive Z pointing toward the viewer. Flat front-facing surfaces must be RGB (128, 128, 255). Create smooth, believable surface curvature. No original colors, ink outlines, ambient occlusion, lighting, or cast shadows.

### 03 · [Roughness Map](prompts/roughness.txt)

> Based on the reference image, generate a strictly pixel-aligned grayscale PBR roughness map. Preserve the original composition, proportions, and material boundaries. Black represents a perfectly smooth glossy surface, while white represents a fully rough matte surface. Use dark gray for gemstones, eyes, and polished gold, medium gray for silky hair and gloves, lighter gray for skin, and near-white for matte fabric and paper. No baked lighting, reflections, shadows, or original colors.

## Blender 搭建步骤

### 1　分离纸面和人物

在 `scripts/card/relief.py` 里从原画和灰度图建立带遮罩的网格，共 502,960 个顶点。保留印刷坐标 `Print UV`，另存采样深度的 `Relief UV` 和边缘权重 `Edge lock`。纸面、菱格、圆角金边另建几何，借用干净的菱格单元补齐视角变化后露出的底纹。

### 2　将深度接入几何节点

![几何节点主路径](illustrations/chapter-06-374.png)

在「人物与月相浮雕」的修改器中调节深度。先对深度值做 195 次属性模糊。V2 的局部 Z 偏移为 `((平滑深度 − 0.254) × 0.50 + 0.307) × 1.08 × 边缘权重`。X、Y 保持为零。这样人物与底板之间有间隔，人物内部的高度差也更柔和。教程的金色网格按印刷 UV 画在真实置换表面上，便于侧视观察，格线间距不代表实际网格密度。

### 3　材质受光与对齐

![着色器主路径](illustrations/chapter-06-564.png)

将法线图接入 **Normal Map → Object Space**，再接入原理化 BSDF 的法线输入。粗糙度先经过分区高光组，再接入 BSDF。原画保留 sRGB。两套坐标互相独立，所以调整深度取样时，印刷图案仍停留在原位。

粗糙度图右侧留白较多。以菱格边框和双眼为锚点，设置映射节点 X 缩放为 `2.711 × 849 / 2544 ≈ 0.90473`，X、Y 位移分别为 `−0.55 / 2544`、`−0.97 / 3184`。法线图也有轻微的亚像素校准。教程里的节点图展示主要路径，全部连线可在「深度」「材质」工作区和 [scene.json](editing/scene.json) 中核对。

| V2 控制项 | 初始值 | 对照实验 |
| --- | ---: | --- |
| 浮雕深度 | 1.08 | 设 0，观察皇冠与底纹的距离 |
| 深度平滑 | 195 | 与 V1 的 47 对照 |
| 法线强度 | 0.93 | 将白模对照设 1，切换法线强度 0 和 0.93 |
| 基础粗糙度 | 0.46 | 将粗糙贴图权重设 0，观察统一粗糙度 |
| 粗糙贴图权重 | 1.00 | 恢复后观察眼睛、金边和发丝 |
| 灰度指数 | 1.30 | 设 1 对照原始灰度 |
| 仅看高光 | 0.00 | 设 1 单看反光，教程比较镜头另加 1.98 档曝光 |

### 4　修正手牌与月相

[修正脚本](scripts/motion/support.py) 只向内收缩深度取样坐标。七个月相沿半径缩至 33%，手中卡牌沿两个方向分别缩至 21% 和 26%。避免边缘顶点读到较远的背景，配合高度压缩和平滑保持直线。对照镜头在 V2 机位恢复 V1 的采样和落差，便于隔离变量。

### 5　布光和相机

![灯位投影与场景渲染](illustrations/chapter-08-544.png)

在「00 / 摆幅与灯光控制」集合选中控制器，按 N 打开自定义属性。V2 使用长焦透视，水平摆角为 ±18°，俯仰控制值为 8°，倾斜控制值为 3.65°。第 1、46、91、136 帧分别为暖金正面、冰蓝右摆、赤金推近和玫紫左摆。第 181 帧回到起点，输出第 1 至 180 帧。

主光、补光和底光先定明暗。随后开启胭脂和孔雀蓝两侧轮廓灯，两盏条形灯负责皇冠及宝石的反光，第八盏聚光灯斜扫牌面。[灯光脚本](scripts/motion/light.py) 控制位置、颜色与强度。教程的灯位图从每帧场景位置投影生成，右侧展示对应阶段的 EEVEE 渲染。

## 编辑、构建与复现

### 工程目录

- `assets/`、`prompts/` 保存源图与三份英文参考词。
- `blender/` 保存两版动画、剪辑工程，以及只含本项目节点的 `shaders.blend`。
- `editing/` 包含十个无字幕章节、实验渲染、灯位与节点数据、48 kHz 配音和合成清单。
- `narration/` 和 `subtitles/` 保存十段 WAV、旁白稿、句子起点、55 条字幕及 SRT、VTT、ASS 三种字幕。
- `scripts/` 包含场景重建、实验渲染、动态图形、剪辑、合成与校验脚本。
- `previews/` 保存两版循环和同步对照，完整发布包另附 1080p 教程。
- `docs/` 是 GitHub Pages 静态站点，网页使用 720p 教程。大文件在 [Releases](https://github.com/ling99LL/hearts-and-moons-blender/releases) 提供。

### 只改剪辑

打开 `blender/tutorial.blend`。第 1 轨为混好的旁白，第 2 轨为 10 个章节镜头，第 3 轨为带淡入淡出的可编辑文本条。双击字幕可改字，移动片段可改变切点。图层展开、连线、标记和分屏已合成到各章视频中，其可编辑源在 `draw.py`、`chapters.py`、`endings.py`。修改后可以只重算指定章。主发布版以 FFmpeg 和 ASS 合成，Blender 直接输出时字幕抗锯齿、字距和入场效果可能略有不同。

### 从源码复现

下列命令在仓库根目录运行。准备 Blender 5.3、Python 3.11 和带 libx264、libass 的 FFmpeg。把 `blender` 与 `ffmpeg` 加到 PATH。也可通过环境变量 `FFMPEG_BINARY` 指定 FFmpeg 可执行文件。Windows 版使用系统字体绘制标题，其他平台会回退到随附的 Moon Text 字体，排版可能略有不同。先在工程副本中操作，渲染和导出脚本会更新相应的同名文件。

```sh
python -m pip install -r requirements.txt
blender -b --factory-startup --python-exit-code 1 -P scripts/check_project.py -- --render-samples
```

检查脚本验证相对路径、打包的图像、关键参数、时间线与字幕，并把样帧写入 `rebuild/check/`。下列可选命令从贴图和节点库重新创建 V1、V2，在 `rebuild/` 写入全新的工程，已有同名输出时会停止。保留的正式版位于 `blender/`。

```sh
blender -b --factory-startup --python-exit-code 1 -P scripts/card/start.py
blender -b --factory-startup rebuild/V1.blend --python-exit-code 1 -P scripts/motion/swing.py
```

若改过场景，先从 Blender 输出两版的 180 帧 MP4 并替换 `previews/V1.mp4` 与 `previews/V2.mp4`。下列操作从 `blender/` 渲染实验，重建字幕和动效，并将 1080p MP4 输出到工程根目录的上一级。

```sh
blender -b --factory-startup --python-exit-code 1 -P scripts/passes.py
python scripts/audio.py
python scripts/film.py
blender -b --factory-startup --python-exit-code 1 -P scripts/assemble.py
python scripts/webmedia.py
```

只改第 6 章可执行 `python scripts/film.py 6 export`。仅重导出成片执行 `python scripts/film.py export`。全片重建的片长固定为 180 秒。单独更新网页可执行 `python -m http.server 8000 --directory docs`，访问 [localhost](http://localhost:8000/)。

### 配音与安全

已附原始录音，普通复现可跳过在线合成。换稿时编辑 [chapters.json](narration/chapters.json)，竖线为字幕分句点。通过本机凭据管理工具向当前进程注入 `MIMO_API_KEY`，将需要重录的旧 WAV 移出目录，然后执行 `python scripts/voice.py 3` 等指定章命令。脚本只补缺失文件，调用 [小米 MiMo V2.5 TTS](https://mimo.mi.com/docs/zh-CN/quick-start/usage-guide/audio/speech-synthesis-v2.5) 的「冰糖」音色，可能产生 API 费用。不要把密钥放进文件或提交记录。

按照新录音的实际停顿更新 [starts.json](narration/starts.json) 中该章的起点秒数。缺少时间点时，脚本按字数估算。执行 `python scripts/audio.py` 生成 48 kHz 单声道混音和字幕，再重建剪辑、导出。高清版已带中文字幕，外置字幕供编辑和检索。

## 常见问题

**为什么只转到 18°？** 单张画只能提供正面信息。大角度观察可能露出空隙，发梢也可能拉伸。换图时要重新标定轮廓、底纹和手牌坐标，不能直接沿用本例的位置。

**打开教程只有字幕？** 请下载完整压缩包并解压后打开。剪辑画面和声音从相对路径读取，单独移动 `tutorial.blend` 会找不到素材。

**头发明暗颠倒或金边高光错位？** 检查非彩色读取、物体空间与 +Y 朝向，之后单独校准粗糙度映射。暂停在 46 帧比较更容易发现偏差。

## 署名与许可

原画由项目方提供，作品编号 **152729589**，保留签名。贴图生成工具为 Gemini Nano Banana 3，中文合成语音为小米 MiMo V2.5 TTS「冰糖」。项目发布者为 [ling99LL](https://github.com/ling99LL)。自编脚本和网页代码采用 [MIT](LICENSE)，原画、贴图、工程、配音和视频等另见 [素材使用说明](ASSET_NOTICE.md)。
