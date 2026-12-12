# 第 06 课 Agent Loop · 视频制作笔记 (Pilot)

- 日期：2026-12-12
- 课程：Agent Engineering from Scratch，第 06 课 The agent loop
- 成品：`video-06-agent-loop.mp4` — **24 张 slide，20 分 47.6 秒（1247.6 s），26.3 MB（27,552,276 字节）**
- 分辨率 1920×1080，H.264 + AAC，**10 fps**（静态幻灯片，10 fps 与 30 fps 观感无差别，编码快约 3 倍）
- 语言：中文配音（avocado_v2:vd2_exacting_pillar，语速 75）
- 讲稿全文约 4,853 字（TTS 段文本实测），24 段，每段 45–60 秒
- 未提交、未推送，仅本地交付审阅。

## 校验结果（全部通过）

- ffprobe：video h264 1920×1080 + audio aac，duration 1247.625333 s，bit_rate 176,670 — **落在 19–21 分钟要求内（20.8 分钟）**
- 音频总时长 1247.96 s，与视频总时长相差 0.33 s（拼接无间隙、无重叠）
- 抽帧验证（ffmpeg 解码 3 帧）：t=55 s → slide-02，t=620 s → slide-13「预算 = Agent 的安全带」，t=1220 s → slide-24「写出你的第一个 Agent」——时间戳与 slide 序号对应，画面清晰、文字无溢出、图无裁切
- 目视抽查 slide：01、03、15（截图阶段）+ 上述 3 帧，共 6 张，均通过
- 24 张 slide PNG + 24 段 MP3 全部存在，无缺失；TTS 24 段零失败

## 每段时长（秒，ffprobe 实测）

| 段 | 时长 | 段 | 时长 | 段 | 时长 | 段 | 时长 |
|---|---|---|---|---|---|---|---|
| 01 | 52.32 | 07 | 50.67 | 13 | 44.96 | 19 | 56.64 |
| 02 | 46.88 | 08 | 53.28 | 14 | 52.27 | 20 | 59.04 |
| 03 | 48.54 | 09 | 41.28 | 15 | 60.75 | 21 | 53.39 |
| 04 | 55.20 | 10 | 54.94 | 16 | 50.19 | 22 | 53.44 |
| 05 | 51.90 | 11 | 49.12 | 17 | 52.22 | 23 | 54.30 |
| 06 | 53.02 | 12 | 48.54 | 18 | 50.51 | 24 | 54.56 |

合计 1247.96 s。最长 15 段 60.75 s，最短 09 段 41.28 s。

## 文件清单

| 文件 | 说明 | 大小 |
|---|---|---|
| `script.zh-CN.md` | 中文讲稿，24 段 | 15 KB |
| `slide-01.png` … `slide-24.png` | 1920×1080 幻灯片 | 约 18 MB 合计 |
| `audio-01.mp3` … `audio-24.mp3` | 每段配音 | 约 20 MB 合计 |
| `seg-01.mp4` … `seg-24.mp4` | 每段合成的中间片段 | 约 28 MB 合计 |
| `video-06-agent-loop.mp4` | **成品** | 26.3 MB |
| `build_slides.py` | 生成 24 张 HTML slide 的脚本 | 24 KB |
| `screenshot_slides.js` | Puppeteer 截图脚本 | 1 KB |
| `assemble.sh` | 合成脚本（见下） | 1 KB |
| `concat.txt` | ffmpeg concat 清单（自动生成） | <1 KB |
| `segments/` | 每段 TTS 输入文本 seg-01.txt … seg-24.txt | — |
| `assets/` | slide 引用的课内 SVG 图转 PNG | — |

## 用过的命令

### 1. Slides（HTML → PNG，Puppeteer + Chromium，--no-sandbox）

```bash
cd /home/hatch/workspace/agent-engineering-from-scratch/v0.4/lessons/06-agent-loop/video
python3 build_slides.py        # 生成 slide-01.html … slide-24.html
node screenshot_slides.js      # 1920×1080 截图 → slide-01.png … slide-24.png
```

Puppeteer 位置：`/home/hatch/workspace/.scratch/mmd-cli/node_modules`（用其自带 Chromium，`--no-sandbox --disable-dev-shm-usage --disable-gpu`，启动超时 90000 ms）。

### 2. 配音（每段一次 TTS 调用，同一声音）

```bash
for i in $(seq -w 1 24); do
  /opt/hatch/bin/tts speak --voice avocado_v2:vd2_exacting_pillar --language zh \
    --speed 75 --format mp3 --output audio-$i.mp3 --text-stdin < segments/seg-$i.txt
done
```

- 24 段全部一次成功，零失败。总耗时约 6 分钟。
- 实测语速：speed 100 时 5.17 字/秒，speed 75 时 3.88 字/秒（线性缩放）。
- 注意：原任务说明里“3000–3600 字讲 20 分钟”与实测不符——20 分钟在 speed 75 下需要约 4,800–5,000 字；本讲稿实际 4,853 字，刚好 20.8 分钟。

### 3. 合成（ffmpeg 8.1.2）

`assemble.sh` 核心逻辑：

```bash
for i in $(seq -w 1 24); do
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "audio-$i.mp3")
  ffmpeg -y -v error -loop 1 -framerate 10 -i "slide-$i.png" -i "audio-$i.mp3" \
    -t "$dur" -c:v libx264 -preset veryfast -tune stillimage -pix_fmt yuv420p -r 10 \
    -c:a aac -b:a 128k -shortest "seg-$i.mp4"
done
printf "file 'seg-%s.mp4'\n" $(seq -w 1 24) > concat.txt
ffmpeg -y -v error -f concat -safe 0 -i concat.txt \
  -c:v libx264 -preset veryfast -tune stillimage -pix_fmt yuv420p -r 10 \
  -c:a aac -b:a 128k -movflags +faststart video-06-agent-loop.mp4
ffprobe -v error -show_entries stream=codec_name,codec_type,width,height,r_frame_rate \
  -show_entries format=duration,size,bit_rate -of default=noprint_wrappers=1 video-06-agent-loop.mp4
```

### 4. 校验

```bash
ffmpeg -y -v error -ss 55   -i video-06-agent-loop.mp4 -frames:v 1 /tmp/check-f1.png
ffmpeg -y -v error -ss 620  -i video-06-agent-loop.mp4 -frames:v 1 /tmp/check-f2.png
ffmpeg -y -v error -ss 1220 -i video-06-agent-loop.mp4 -frames:v 1 /tmp/check-f3.png
```

## 制作中遇到的问题

1. **30 fps 编码太慢**：本机 1.5 核共享 CPU，1920×1080 30 fps + libx264 默认 preset 编码约 85 秒/段，24 段要 ~35 分钟。先改 `-preset veryfast -tune stillimage`（约 60 秒/段），再降到 **10 fps**（约 22 秒/段），总合成约 10 分钟。静态幻灯片 10 fps 足够。
2. **讲稿字数估算**：speed 75 下 20 分钟 ≈ 4,850 字，不是 3,000–3,600 字。批量生产时按 3.88 字/秒反推字数（20 分钟 → 约 4,700–5,000 字）。
3. **无其他问题**：TTS 零失败，截图零失败，拼接一次成功。

## 批量做其余 45 章要改什么

1. **讲稿**：每章写一份 `script.zh-CN.md`，24 段左右、每段 45–60 秒、全文约 4,800–5,000 字；段与 slide 一一对应。讲稿是主要人力成本，slide/配音/合成可全自动。
2. **Slides**：把 `build_slides.py` 改成模板化——输入讲稿分段 + 每段标题/要点/配图，输出 HTML；配图优先复用该章 `docs/diagrams/` 下现成的 SVG（转 PNG），没有现成图的段再画简图。样式（深靛紫 + 荧光绿）已固定在模板里，不用每章重调。
3. **配音**：同一条 TTS 循环命令，换 `segments/` 目录即可；声音、语速（75）保持不变，单章约 6 分钟。
4. **合成**：`assemble.sh` 已通用——只要文件命名保持 `slide-NN.png` / `audio-NN.mp3` / `seg-NN.txt`，改目录名和段数即可跑。保持 10 fps + `veryfast` + `stillimage`。
5. **校验**：每章跑 ffprobe（总时长 19–21 分钟）+ 抽 3 帧看 slide 是否对应、文字是否溢出。
6. **耗时估算（单章）**：讲稿撰写为主；slide 生成+截图约 5 分钟，配音约 6 分钟，合成约 10 分钟，校验约 5 分钟。

## 未决事项

- **配音语言**：本 pilot 为中文配音。英文配音需把讲稿全文翻译成英文并重新合成（英文语速与中文不同，段时长会变，需重跑合成与校验；slide 上的中文标题也需换成英文版）。
- zh-CN 课文页面复用的 SVG 图本身是英文标注，slide 里未做中文本地化——与 v0.4 课程现状一致。

---

# v2（2026-12-12）：女声 + 更快语速 + 字幕

- 成品：`video-06-agent-loop-v2.mp4` — **24 张 slide（复用 v1 的图），20 分 34.2 秒（1234.20 s），29.0 MB（30,386,436 字节）**
- 分辨率 1920×1080，H.264 + AAC，10 fps；v1 文件（`video-06-agent-loop.mp4` 及其音频/讲稿）未动，v2 全套文件以 `2` 后缀并存（`audio2-NN.mp3`、`slide2-NN.png`、`seg2-NN.mp4`、`segments2/`、`script-v2.zh-CN.md`）。
- 未提交、未推送，仅本地交付审阅；**未上传 YouTube**（另行安排）。

## 改动

- **声音**：`avocado_v2:vd3_vd2_brittle_fan`（Brisk Skate），目录里唯一的中文口音女声（`tts voices --gender F --accent Chinese` 仅此一个结果）。每次 TTS 返回的 `voice` 字段都确认是该 ID，无替换。v1 声音 `avocado_v2:vd2_exacting_pillar`（男声）未再使用。
- **语速**：`--speed 95`（v1 是 75）。实测该声音在 speed 95 下约 **5.73 字/秒**（3 段校准：5.66 / 5.83 / 5.62；全片实测 7069 字 / 1234.53 秒 = 5.73）。
- **讲稿**：v2 共 **7,069 字**（v1 4,853 字），24 段结构不变，每段在 v1 基础上加深（更多例子、数字、边界情况）。生成脚本 `build_script_v2.py`，段文本在 `segments2/seg-NN.txt`，全文在 `script-v2.zh-CN.md`。
- **字幕**：`subtitles.srt`（24 条 cues，每段一条，时间=实测音频段边界；生成脚本 `gen_srt.py`，时长表 `durations2.json`）。字幕同时烧录进成片（见下），SRT 单独保留，供 YouTube 上传字幕用。

## 校验结果（全部通过）

- ffprobe：video h264 1920×1080 10 fps + audio aac，duration 1234.20 s，落在 19–21 分钟要求内（20.6 分钟）；音频总时长 1234.53 s，与视频相差 0.33 s（与 v1 的 0.33 s 一致，拼接舍入）。
- 抽帧验证（ffmpeg 解码 3 帧）：t=55 s → slide-02 + 第 2 段字幕；t=620 s → slide-13「预算 = Agent 的安全带」+ 第 13 段字幕；t=1220 s → slide-24「写出你的第一个 Agent」+ 第 24 段字幕——时间戳与 slide 序号对应，字幕文本与该段配音一致，无溢出。
- SRT 边界核对：cue 2 起止 53.148–101.790（实测段边界 53.15–101.79）；cue 13 起止 594.192–640.855（594.19–640.86）；cue 24 起止 1182.899–1234.531（1182.90–1234.53）。
- TTS 24 段零失败（每段返回 `ok: true`，voice 均为新女声）。

## 每段时长 v2（秒，ffprobe 实测）

| 段 | 时长 | 段 | 时长 | 段 | 时长 | 段 | 时长 |
|---|---|---|---|---|---|---|---|
| 01 | 53.15 | 07 | 50.41 | 13 | 46.66 | 19 | 54.45 |
| 02 | 48.64 | 08 | 47.42 | 14 | 53.02 | 20 | 56.43 |
| 03 | 46.92 | 09 | 46.37 | 15 | 58.54 | 21 | 52.31 |
| 04 | 50.28 | 10 | 53.15 | 16 | 53.48 | 22 | 53.99 |
| 05 | 49.48 | 11 | 46.58 | 17 | 54.28 | 23 | 49.95 |
| 06 | 53.53 | 12 | 48.26 | 18 | 55.59 | 24 | 51.63 |

合计 1234.53 s。最长 15 段 58.54 s，最短 09 段 46.37 s。

## 用过的命令

### 1. 选声 + 校准语速

```bash
/opt/hatch/bin/tts voices --gender F --accent Chinese
# 唯一结果：avocado_v2:vd3_vd2_brittle_fan  Brisk Skate  F  Chinese  Light
/opt/hatch/bin/tts speak --voice avocado_v2:vd3_vd2_brittle_fan --language zh \
  --speed 95 --format mp3 --output /tmp/calib-01.mp3 --text-stdin < segments/seg-01.txt
# 校准：seg-01/10/15 实测 5.66 / 5.83 / 5.62 字/秒 → 20 分钟需约 6,800 字
```

### 2. 讲稿 v2

```bash
python3 build_script_v2.py   # 读 v1 各段 + 扩展，写 segments2/seg-NN.txt 与 script-v2.zh-CN.md
# 输出：TOTAL v2 chars: 7069（预估 1240 s = 20.7 分钟）
```

### 3. 配音 v2（每段一次 TTS 调用，同一女声）

```bash
for i in $(seq -w 1 24); do
  /opt/hatch/bin/tts speak --voice avocado_v2:vd3_vd2_brittle_fan --language zh \
    --speed 95 --format mp3 --output audio2-$i.mp3 --text-stdin < segments2/seg-$i.txt
done
# 24 段全部一次成功，零失败，总耗时约 7.7 分钟
```

### 4. 字幕

```bash
python3 gen_srt.py            # 量每段音频时长 → subtitles.srt（24 cues）+ durations2.json
for i in $(seq -w 1 24); do cp slide-$i.png slide2-$i.png; done   # 复用 v1 slide 图
```

### 5. 合成（assemble2.sh）+ 烧录字幕

```bash
bash assemble2.sh             # 每段编码 seg2-NN.mp4 → 拼接 video-06-agent-loop-v2-nosub.mp4
ffmpeg -y -v error -i video-06-agent-loop-v2-nosub.mp4 \
  -vf "subtitles=subtitles.srt:force_style='FontName=Noto Sans CJK SC,FontSize=8,PrimaryColour=&HFFFFFF&,BackColour=&H80000000&,BorderStyle=4,Alignment=2,MarginV=12'" \
  -c:v libx264 -preset veryfast -tune stillimage -pix_fmt yuv420p -r 10 -c:a copy \
  -movflags +faststart video-06-agent-loop-v2.mp4
```

## 制作中遇到的问题

1. **字幕字号第一次烧错**：`FontSize=28` 烧出来字巨大、盖住整张 slide。原因是 ffmpeg 的 subtitles 滤镜把 SRT 转 ASS 时默认 PlayResY=288，1080p 下字号放大 1080/288=3.75 倍（28 号 → 约 105px）。改 `FontSize=8` 后渲染约 30px，`MarginV=12`（渲染约 45px），底部黑底框 4 行，清晰可读。批量生产时直接用 FontSize=8。
2. **字幕与 slide 底部内容的遮挡（已知取舍）**：每段一条 cue、约 300 字，字幕框 4 行高，底部会盖住 slide 页脚，个别 slide 底部的总结行（如 slide-13 的“没有预算的循环，就是一辆没有刹车的车。”）会被部分遮住。想彻底避免，需把每段字幕拆成 2–3 条短 cues（本 v2 按任务要求保持每段一条）。
3. **无其他问题**：TTS 零失败，合成一次成功，字幕时间轴与音频边界逐段核对一致。

## 批量做其余 45 章时 v2 相对 v1 的变化

- 讲稿：每章约 6,800–7,100 字（speed 95、女声 5.73 字/秒；v1 是 speed 75、男声 3.88 字/秒、约 4,850 字）。
- 配音：换 voice ID 与 `--speed 95`，其余命令不变；单章约 8 分钟。
- 字幕：每章跑 `gen_srt.py`（改目录与段数）出 SRT，合成后用同一条烧录命令（FontSize=8），SRT 另存一份供 YouTube 上传。
- 其余（slide 生成、合成、校验）与 v1 相同；单章总机器耗时约：配音 8 分钟 + 合成 10 分钟 + 烧录 5 分钟 + 校验 5 分钟。

---

# v2-fixed（2026-12-12）：字幕拆短，1 行，不再遮 slide 底部

- 成品：`video-06-agent-loop-v2-fixed.mp4` — **20 分 34.2 秒（1234.20 s），26.5 MB（27,750,228 字节）**，与 v2 同长（音频直接复制）
- 分辨率 1920×1080，H.264 + AAC，10 fps；从无字幕中间片 `video-06-agent-loop-v2-nosub.mp4` 重烧，未动 slides/音频
- 未提交、未推送，仅本地交付审阅；**未上传 YouTube**（另行安排）
- 未动的文件：`subtitles.srt`（20,818 字节）、`video-06-agent-loop-v2.mp4`（30,386,436 字节）、`video-06-agent-loop-v2-nosub.mp4`（26,314,827 字节）、全部 v1 文件

## 缺陷（v2 已确认）

- v2 每段一条 cue、约 300 字，烧出来 4 行高（框 y≈912–1035），盖住 slide 页脚，slide-13 的总结行「没有预算的循环，就是一辆没有刹车的车。」被盖住一半。

## 改动

- **字幕拆分**：`subtitles-fixed.srt`，**142 条 cues**（生成脚本 `gen_srt_fixed.py`）。每条在句界（。！？；，过长句在 ，、：；处再分）切分，**每条 ≤68 字 → 只渲染 1 行**（实测 FontSize=8 在 1920px 下一行约 70–74 个汉字）。每段的时间按字数比例细分，毫秒取整、前后衔接（上一条结束 = 下一条开始，无间隙无重叠）。全文与原 `subtitles.srt` 逐字一致（拼接后比对通过，总 7,069 字）。
- **MarginV：12 → 0**（字幕框贴底）。FontSize=8、Noto Sans CJK SC、白字 + 半透明黑底框、底部居中，其余样式与 v2 完全相同。

## 为什么是 1 行、142 条（而不是 2 行、约 60 条）

- slide 页脚在 y 1001–1022，离视频底边只有 58px。2 行框约 65px 高：MarginV=0 时框顶约 y1015，实测（先烧 30 秒测试片、与无字幕帧逐行比对）页脚行 y1016–1022 被压暗 30–50 亮度点——肉眼看页脚似乎完整，但像素上确实被盖住了。
- 1 行框 34px 高（y 1046–1079），页脚空出 24px。逐行比对与无字幕帧完全一致（差值 ≤0.2）。
- 数字上无法两全：全文 7,069 字，≤90 字/条最少也要 79 条；1 行（≤68 字）最少 104 条；按句界切分实际 142 条。任务简述里的「约 55–65 条」与「页脚不被盖住」在 FontSize=8 + MarginV≥0 的前提下不能同时成立，取了可验收的那条（页脚不被盖住）。

## 用过的命令

```bash
python3 gen_srt_fixed.py        # subtitles.srt → subtitles-fixed.srt（142 cues）
ffmpeg -y -v error -i video-06-agent-loop-v2-nosub.mp4 \
  -vf "subtitles=subtitles-fixed.srt:force_style='FontName=Noto Sans CJK SC,FontSize=8,PrimaryColour=&HFFFFFF&,BackColour=&H80000000&,BorderStyle=4,Alignment=2,MarginV=0'" \
  -c:v libx264 -preset veryfast -tune stillimage -pix_fmt yuv420p -r 10 -c:a copy \
  -movflags +faststart video-06-agent-loop-v2-fixed.mp4
# 烧录约 200 秒
```

## 校验结果（全部通过）

- ffprobe：video h264 1920×1080 10 fps + audio aac，duration 1234.20 s，落在 19–21 分钟要求内（20.6 分钟）；与 v2 同长。
- 抽帧验证（ffmpeg 解码 3 帧）：t=55 s → slide-02 + 1 行字幕「先分清两个词，Workflow 和 Agent。Workflow，工作流，路径是代码写死的。」；t=620 s → slide-13「预算 = Agent 的安全带」+ 1 行字幕「四种预算要一起设，只设一种不够：步数没超，token 可能先超了。预算的数字怎么定？看任务难度。查订单这种简单任务，五步够了；」；t=1220 s → slide-24「写出你的第一个 Agent」+ 1 行字幕「把 run 写出来，跑通测试，你就真正拥有了第一个能自己干活的 Agent。下课。做完实验，对照答案想一想：每个分支为什么存在？」——时间戳与字幕文本对应，三帧字幕均为 1 行、清晰可读。
- 遮挡验证（t=620 帧与无字幕帧逐行比对）：页脚区（y 1001–1022）与总结行区（y 904–935）亮度差值 ≤0.2，像素级一致，**页脚与总结行均未被盖住**；字幕框实测 34px 高（y 1046–1079），三帧一致。

## 制作中遇到的问题

1. **2 行仍盖页脚**：先按 2 行（≤115 字/条、76 条）+ MarginV=0 烧了 30 秒测试片，逐行比对发现页脚行 y1016–1022 被压暗，遂改 1 行重烧。教训：页脚离底边只有 58px，2 行框（65px）在任何 MarginV≥0 下都不可能完全避开。
2. **切分脚本的 bug（已修）**：`chunks[-2] += chunks.pop()` 在原地修改列表时下标解析出错，会丢一整段并重复另一段。改成先 `tail = chunks.pop()` 再 `chunks[-1] = chunks[-1] + tail`。修后全文拼接比对通过。
3. **测试片时间戳注意**：`ffmpeg -ss 600 -i ...`（输入端 seek）会重置时间戳，字幕滤镜按重设后的时间取 SRT，会错位。验证帧务必从成片直接取，不要用输入端 seek 的剪辑验证字幕时间。

## 批量做其余 45 章时 v2-fixed 相对 v2 的变化

- 字幕：每章跑 `gen_srt_fixed.py`（改目录与段数）出 `subtitles-fixed.srt`，烧录时 `MarginV=0`；SRT 另存一份供 YouTube 上传（`subtitles.srt` 原版保留亦可，但上传建议用拆分后的 `subtitles-fixed.srt`，与烧录版一致）。
- 其余（讲稿、配音、slide、合成、校验）与 v2 相同；单章多约 5 分钟烧录。
