# 我还年轻 我还年轻

![封面](docs/cover.jpg)

用老王乐队的《我还年轻 我还年轻》回看 2026 年。全片 5 分 50 秒，一镜到底，由 86 张真实照片制成，其中 84 张摄于 2026 年。照片的来源和授权见 [CREDITS.md](CREDITS.md)。

![日冕与歌词](docs/02.jpg)

## 运行

需要 Python 3.13、ffmpeg 和 OpenGL 3.3，没有显卡也可以渲染。

```bash
pip install -r requirements.txt
apt install ffmpeg fonts-noto-cjk fonts-noto-cjk-extra fonts-dejavu-core libegl1

cd pv
export ACTS=act1,act2,act3,act4,act5,act6 TAIL=0
python assets.py                          # 生成分层素材
python still.py out.jpg 640 224 306.2     # 查看单帧：宽度、时刻（秒）
python render.py work out 1920 4          # 渲染，中断后可继续
python render.py mux out ../media/audio/song.mp3 film.mp4 4200    # 合成成片
```

四核 CPU 渲染 1080p 全片约需两小时。分镜在 `pv/act1.py` 至 `pv/act6.py`，封面用 `python tools/cover.py 输出文件.jpg` 生成。

更换照片时，把图片放进 `media/src`，在 `pv/sources.json` 中登记来源，再运行 `tools/depth.py`；需要抠像的照片还要运行 `tools/matte.py`。
