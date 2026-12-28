# 米时　MISHI

**电饭煲开盖、蒸汽升腾、米粒特写**　·　BA-047　·　30 秒单品广告

[播放或下载成片](07_output/Mishi.mp4)　[分镜表](shotlist.csv)　[工程与授权清单](manifest.json)　[创作及权属链](RIGHTS.md)　[未签字附件](DELIVERY.md)

![六个镜头依次展示倒计时、解扣、开盖、凝露、米粒和上桌](08_preview/Board.jpg)

建议下载站内交付正文所指版本的完整仓库并解压。保留八个一级目录及根目录文件。用浏览器在本地打开 `08_preview/index.html`，即可逐镜播放、核对同帧复渲和调色测试。若浏览器不支持 H.264，可用本地播放器直接打开 `07_output/Mishi.mp4`。

## 一次看完

| 时间 | 镜头与工程 | 动作和检查点 | 小样 |
| --- | --- | --- | --- |
| 00–05 秒 | [01 晨光](01_project/Mishi_S01.blend) | 倒计时归零，指示灯渐暗，机身釉面随相机侧滑反光 | [S01](08_preview/shot_01/S01.mp4) |
| 05–10 秒 | [02 解扣](01_project/Mishi_S02.blend) | 第 45 帧按键到底，59 帧锁舌退开，74 帧起盖，87 帧蒸汽缓存开始出现有效粒子 | [S02](08_preview/shot_02/S02.mp4) |
| 10–15 秒 | [03 开盖](01_project/Mishi_S03.blend) | 接上前镜的 13.4°，镜头绕过铰链。蒸汽在逆光下分流，盖子停在约 97.4° | [S03](08_preview/shot_03/S03.mp4) |
| 15–20 秒 | [04 凝露](01_project/Mishi_S04.blend) | 镜面压纹和一滴下滑的水珠，焦点落向饭面 | [S04](08_preview/shot_04/S04.mp4) |
| 20–25 秒 | [05 米粒](01_project/Mishi_S05.blend) | 贴近表层做横向微距移动，焦平面穿过不同朝向的米粒 | [S05](08_preview/shot_05/S05.mp4) |
| 25–30 秒 | [06 上桌](01_project/Mishi_S06.blend) | 从饭面拉远，余汽消散，片名与产品同框 | [S06](08_preview/shot_06/S06.mp4) |

成片为 6 镜 × 120 帧 ÷ 24 帧/秒 = **30 秒**。各镜内帧号均为 1 至 120，成片连续帧号为 1 至 720。采用硬切，无重复计时或叠化。`shotlist.csv` 的时间出点为下一镜开始时刻。按订单的 25 元/秒计量，30 秒对应 750 元。

## 先查文件

在解压后的根目录打开终端。以下命令中的 `python3`、`blender` 可以换为本机的 Python 及 Blender 可执行文件路径。Windows 也可用 `py -3` 调用 Python。

```sh
python3 -B verify.py
```

Python 3.10 以上的标准库即可。程序逐文件检查 `SHA256SUMS`，逐帧核对场景、相机、帧号、PNG 块校验及扫描行，读取六组粒子数据、拟音母带、分镜和 MP4 时间表。校验整包需要读取全部原图。建议在未经修改的副本中运行。明细表验证文件一致性，版本来源另以站内提交的 Git 版本号核对。

```sh
python3 -B verify.py --ffprobe
```

第二个命令增加可选的视频解码检查，需有 FFmpeg 随附的 ffprobe。成片和小样合计核对 1,440 个视频时间戳。

## 打开与修改

**Blender 4.5.18 LTS**。使用出厂设置，保持自动运行脚本关闭。每份 `.blend` 均可独立打开，没有链接库、外置字体、外部图像或必装插件。`File → External Data → Report Missing Files` 可检查缺失依赖。工程默认停在第 60 帧，切换相机视角即可查看构图，按 F12 可渲染当前帧。

| 在哪里找 | 可以怎样修改 |
| --- | --- |
| `Mishi \| Control rig` | 姿态模式下的三根骨骼分别控制盖、按键与锁舌。固定轴心在世界坐标 (0, 158, 175) 毫米。建议先在第 2 镜的 45、59、74、87 帧跳转。 |
| `Jade \| Glaze`、`Kiln colour` | 在着色器编辑器中调色带，查看第 1、3 或 6 镜锅身颜色变化。 |
| `Pearls • 5110 kernels` | 点域保存方向、尺寸及母体编号。第 31 组集合中可单独编辑九种米粒母体，几何节点保留实例。 |
| `Steam \| Tracer bake` | 第 2 至 6 镜使用 120 个绝对形态键。几何节点从位置、半径生成体积，材质控制散射。 |
| `Runoff \| A`、`In focus • S04` | 前者是滑动水珠，后者是对焦目标。位置曲线可以单独编辑。 |
| `Mishi • S01` 至 `Mishi • S06` | 分镜内的相机均有位置、旋转、焦距与景深动画。工程无人物，绑定用于产品机构。 |

使用 Cycles CPU，1280 × 720，24 fps，各镜采样上限依次为 40、50、58、48、52、50，启用自适应采样及降噪。AgX，Medium High Contrast，显示设备 sRGB。每张原图为每通道 16 位 RGB PNG。工程使用 `//../04_render/shot_NN/mishi_` 相对输出前缀。**重新渲染动画前先在副本中改输出路径**，避免覆盖交付原图。

## 检查场景与复渲

```sh
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P 02_assets/check_scene.py
```

这条命令明确运行随包检查脚本，工程内无需启用自动执行。它会重开六个场景，遍历 720 个时点，核对相机、骨骼、米粒定位、形态键与缓存，并往返跳帧。第 2、3 镜另逐帧检查不同刚性组件组的网格表面相交情况，范围为脚本列明的 313 个硬件网格，未把曲线、米粒、雾或水珠计入这项测试。结果与复渲测量见 [QC.json](08_preview/QC.json)。

```sh
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P 02_assets/replay.py -- --out ../MishiQuick --prepare-only
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P 02_assets/replay.py -- --out ../MishiAgain --shots 2
```

输出目录必须为工程外的新目录。第一条只做复制、重开、修改材质、另存、重开读值。第二条用完整设置重渲第 2 镜的首、中、尾帧及改色后的中间帧。删去 `--shots 2` 即检查全部六镜。完整渲染在 CPU 上需要较长时间。

在 `08_preview/shot_NN` 内，`contact.jpg` 从左到右为第 1、60、120 帧。`compare.png` 上排为原图，下排为复制至独立目录后在同一工作站重渲的三帧。`edit.jpg` 是第 60 帧改动一处着色参数、另存再重开的前后对照。展示图为缩放版本，数值比较使用原分辨率解码值。PNG 内记录的渲染耗时会改变文件哈希，不同硬件的浮点和降噪结果也可能略有区别。

## 缓存、声音与剪辑

蒸汽采用带浮升、阻力、扰动和半径衰减的拉格朗日粒子。每帧积分三次，世界坐标和半径用毫米记录。`03_cache/mist.json` 保存参数、种子与逐帧活动计数。`mist_SNN.npz` 中的 `xyzr` 为 120 × 3392 × 4 的 float32 数组。半径为零代表该槽位未启用。第 1 镜盖子关闭，零缓存用于连续对表。其他镜头的烘焙结果嵌入工程，拖动时间线无需重算。大幅修改开盖时间后应配套调整蒸汽及声音。

拟音见 `06_audio/Mishi_Foley.wav`，48 kHz、24 位、双声道。`cues.csv` 以零起始采样点及镜内帧号记录事件。没有音乐、配音或外部音频素材。

```sh
python3 -B 05_edit/assemble.py --out ../MishiCut --reviews
```

需要支持 PNG、libx264、AAC 的 FFmpeg，制作端使用 6.1.1。脚本直接按六个目录和帧号的顺序读取原图，使用 BT.709 矩阵转换至视频范围 YUV，压制 H.264 High 和 AAC。它在一个新目录中输出 `Mishi.mp4` 与六个 640 × 360 小样。单镜可用 `--shot 3` 代替 `--reviews`。本件没有外置剪辑工程或额外调色文件。

## 可选的源数据重建

在备用目录重建工程可用以下命令。通常直接编辑 `01_project` 即可。

```sh
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P 02_assets/source/compose.py -- --root ../MishiBuild
```

脚本使用随包的米粒表及缓存。需要单独复算这两类数据或拟音时，可用以下三条命令。制作端使用 Python 3.12.3、NumPy 1.26.4 和 SciPy 1.11.4。

```sh
python3 -B 02_assets/source/kernel_pack.py ../new_kernels.csv
python3 -B 02_assets/source/boil.py ../MishiBake
python3 -B 06_audio/foley.py ../MishiSound
```

这些命令只写入指定的新位置。要把新数据用于重建，请在工作副本中对齐相应文件的路径。每份重新保存的 Blender 二进制文件可包含新的内部数据标识，建议用场景和同帧对照检查重建结果。

## 交付范围

[权属说明](RIGHTS.md) 列明制作关系、第三方素材 BOM、许可和署名情况。[未签字文件清单](DELIVERY.md) 与 [明细校验表](SHA256SUMS) 对应实际交付物。可转让权利的转让时间及用途按站内订单约定执行。公开取件没有附加开源许可。
