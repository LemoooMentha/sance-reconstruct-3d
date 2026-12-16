# 山子 SANCE · 实物三维还原与修模

**SANCE 是设计品牌「山子 SANCE」的英文名。** 这套 Skill 由山子 SANCE 设计工作室创作，源于我们为品牌官网还原一块太湖石的实践。

从第一版到第 23 版，我们反复对照实拍视频，修整石面的起伏和孔道。后来，我们把这套方法整理成一份可复用的建模流程，用于自然石、陶器、雕塑和手作产品的三维还原。

> 先看见一整块面，再看见面上的那个小窝。

当主孔旁边有一个小窝时，先观察两者之间的石面是否连续。若把每条暗线都刻成沟，模型就容易出现实物没有的褶皱。

## 使用许可

**非商业使用免费，所有商业用途须先取得山子 SANCE 设计工作室的书面授权并支付约定的授权费。**

- 欢迎非商业使用、修改、翻译和免费分享。再发布时须注明原版由山子 SANCE 设计工作室首创，保留原仓库链接并附许可全文。改编版还须标注改编者和主要修改。
- 接付费订单、出售模型、企业内部商业项目、商业引流、收费课程、会员服务和付费分发均须付费授权。署名不能替代授权。

[完整许可条款](LICENSE.md) · [申请商业授权](https://github.com/LemoooMentha/sance-reconstruct-3d/issues/new)

## 使用方法

将仓库下载到支持 SKILL.md 的工具所使用的技能目录，保留文件夹名 `sance-reconstruct-3d` 和内部目录结构。也可以直接阅读[建模流程](SKILL.md)，从[工作台](references/workbench.md)复制开工指令或验收表。

提供实拍照片、视频、需要修改的模型和已确认的形体要求。只有部分素材时，标出无法核实的角度。

> 使用 $sance-reconstruct-3d。以现有灰模为基线，保持已确认的大形。逐面排查多余的挤褶，核对孔道在转动时的变化。给我同机位的实拍、原版和修订版对照，并标明仍有疑问的位置。

只需要验收时，可以明确要求「暂停改模，只对照和诊断」。

## 复核脚本

[review.py](scripts/review.py) 读取已有测量表或网格。脚本不负责从照片直接生成模型。CSV 复核只需 Python 3 标准库。网格检查另需 NumPy 和 trimesh。

```bash
python3 scripts/review.py --help
python3 scripts/review.py --outline outlines.csv
python3 scripts/review.py --ports before.csv after.csv
python3 scripts/review.py --sequence old-sequence.csv new-sequence.csv
python3 -m pip install numpy trimesh
python3 scripts/review.py --mesh before.glb after.glb
```

以上文件名为示例。输入字段和计算方法见[复核命令](references/workbench.md#复核命令)。请在相同机位和裁切下比较轮廓，将孔道透光和面的连续性分开判断。外轮廓重合度不能代表整件实物的还原率。

仓库仅含方法、模板和复核工具。案例中的段号与帧号用于说明定位方法，原始影像与三维模型未随仓库发布。

---

**山子 SANCE**　不做东方的样子，做东方正在成为的样子。

Created by 山子 SANCE Design Studio.
