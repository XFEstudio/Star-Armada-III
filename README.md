# 星系舰队III

[分账号发布文件](双版本分账号发布/) · [本地安装和国服发布步骤](双版本分账号发布/发布说明.md) · [下载纯净版与 2027 版整包](https://github.com/XFEstudio/Star-Armada-III/releases/download/sa3-dual-split-20261219/Star-Armada-III-Pure-2027.zip)

本次提供两张独立主图和一个通用模组，均为本地测试用编辑器源文件。主图保留各自的玩法、脚本、存档声明、地图信息和界面。共用资源包沿用最初的 2027 文件名，里面只有美术、音效和模组元数据。

| 编辑器文件 | 大小 | 内容 |
| --- | ---: | --- |
| [星系舰队III纯净版](双版本分账号发布/Maps/星系舰队III纯净版.SC2Map) | 27.0 MiB | 基于国服 1.4 的修复版 |
| [星系舰队III 2027](双版本分账号发布/Maps/星系舰队III%202027.SC2Map) | 27.1 MiB | 战术测试版，包含独立战报、回放与处罚逻辑 |
| [SA3_2027_Assets](双版本分账号发布/Mods/SA3_2027_Assets.SC2Mod) | 275.6 MiB | 两版共用，2,009 个素材只需发布一次 |

本地打开前将模组复制到游戏安装目录的 `Mods` 文件夹。线上发布时，先在国服发布共用模组，再分别给两张地图绑定该战网依赖。这里保留本地引用，未预填线上编号。旧版完整地图和版本记录仍保留在原目录。

## 从 Git 获取

三个二进制文件使用 Git LFS。只需要编辑器源文件时，直接下载上方整包即可。若想保留 Git 记录，可以按以下步骤只拉取本次用到的文件。

```powershell
git lfs install
git clone --config "lfs.fetchinclude=双版本分账号发布/**,国服1.4版/**" https://github.com/XFEstudio/Star-Armada-III.git
Set-Location Star-Armada-III
git lfs pull --include="双版本分账号发布/**,国服1.4版/**"
```

## 重建与校验

在仓库根目录用 Git、Python 3.11 或更高版本和 mpyq 0.2.5 运行。保留 Python 的断言检查。重建只需国服 1.4 完整地图、两份版本差异文件、脚本和哈希清单，无需网站、采集器或玩家存档。请选择尚不存在的输出目录。

```powershell
python -m pip install mpyq==0.2.5
python work/split_release/rebuild.py ./rebuilt
```

程序先核对 1.4 源图的 SHA-256，在临时目录中依次应用纯净版和 2027 版差异，生成模组与两张主图，再与发布目录中的 JSON 比对。生成文件的字节级一致性在 Python 3.12 下验证过。若重新压缩使用的 zlib 版本不同，产生的哈希可能有差异。

已有新版本完整地图时，可直接拆分。以下命令中的文件名代表自己保存的完整源图。

```powershell
python work/split_release/split_maps.py "./2027完整版.SC2Map" ./next --pure "./纯净完整版.SC2Map"
```

只更新单张主图时，使用 `--reuse` 指定原共用模组。新加或修改的素材留在主图，模组文件保持原样。若删除了已在模组中的资源，脚本会停止并要求检查。已在编辑器中完成战网依赖绑定时，可同时加上 `--online-from` 并指定已绑定的参考地图。

```powershell
python work/split_release/split_maps.py "./纯净完整版.SC2Map" ./next-pure --reuse "./双版本分账号发布/Mods/SA3_2027_Assets.SC2Mod"
```
