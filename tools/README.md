# 检查工程和重新出图

从仓库根目录执行。检查脚本用 Python 3.10 及以上版本的标准库，离线运行，不访问 PLC。请使用默认调试设置，保留断言。

```powershell
python -X utf8 tools/check.py
```

脚本先检查 V13 SP1 归档的 CRC、版本、硬件型号和变量名标记，核对首次整站编译记录，再检查 PLC 符号表、输入输出点表、数据词典、画面坐标、三个位图尺寸、网络编号和首轮输出，再调用 `verify_scl.py` 。归档检查仅确认容器完整性与标记存在。实际效果请在博途中恢复、编译，再用模拟 CPU 或获准的实验台验证。执行段测试只支持本项目的 SCL 子集。保存最新测试结果时可单独运行以下命令，两个已有的模型结果文件会更新。

```powershell
python -X utf8 "03 博途程序/verify_scl.py" --save
```

## 重新生成博途符号源

`python -X utf8 tools/tia_sources.py` 核对 PLC Tags 工作表和变量 CSV，再从绝对地址的 FB 生成符号版本、实例 DB 和一个 Main 调用。输出位于 `build/materials/03 博途程序`。自检脚本还会比较仓库中的已发布版本。程序不会启动博途、访问控制器或改写现有工程。

## 生成图纸与文档底稿

当前发布的[22 页报告](../01%20设计报告/天塔之光的系统设计_学习版.pdf)和[6 页讲稿](../05%20调试与答辩/答辩讲稿与上机核对单.pdf)已按仿真存档修订。下列排版脚本生成早期底稿。正文中的实测表、第 16 拍对照图、页码和离线练习页需另行维护。修改报告请从[可编辑稿](../01%20设计报告/天塔之光的系统设计_学习版.docx)开始，修改后检查目录与答辩材料中的页码。

生成器使用 Windows 系统字体，包含微软雅黑和 Consolas。安装依赖后逐项运行，发生错误时先检查输出。结果写入本地 `build/materials`，中间图写入 `build/figures`，不会覆盖公开版原件。

```powershell
python -m pip install ezdxf reportlab python-docx pymupdf
foreach ($step in 'base','circuit','lad','defense','figs','render','report') {
    python -X utf8 "tools/$step.py"
    if ($LASTEXITCODE -ne 0) { throw $step }
}
```

- `base.py` 保存灯序、端子和变量定义，输出点表与时序 CSV。原图逐格核对表是独立记录，原始教材图片未随项目分发。
- `circuit.py` 和 `draft.py` 生成 4 张 A3 图纸及 DXF。`lad.py` 绘制 5 页梯形图。`defense.py` 生成上机核对材料。
- `figs.py` 和 `render.py` 生成文内插图。附录 B 的主程序和变量表分别取自仓库内 `03 博途程序/V13程序块与变量表_博途打印选页.pdf` 的第 1、5 页。更新工程后，请从博途重新打印并检查截取范围。
- `report.py` 和 `wdoc.py` 输出 Word。打开生成的 DOCX 检查分页和目录，再用 WPS 或 Word 导出 PDF。
- 上述脚本用于出图和排版。改动动作时序后请同步修改 SCL、指令表、单独编写的测试期望和正文，并在博途中重新编译。勿将新生成的表直接当作已经独立验收的参考数据。

## 生成 FreeCAD 图册

使用上面的 Python 依赖和 FreeCAD 1.1.4。将 FreeCAD 的 bin 目录加入当前终端的搜索路径，或将下面的 freecadcmd.exe 改为本机可执行文件的完整路径。

```powershell
python -X utf8 tools/cad_pages.py
if ($LASTEXITCODE -ne 0) { throw '图页生成失败' }
Push-Location 'build/figures/FreeCAD'
try {
    & freecadcmd.exe '..\..\..\tools\freecad_book.py'
} finally {
    Pop-Location
}
```

程序在当前输出目录生成 TowerLight_A3.FCStd，关闭后重新打开验证。成功时显示 CAD_BOOK_VERIFIED。已有同名文件时只复核原文件，如需重建请先将旧图册改名。打开成品不需要携带旁边的 SVG 文件。在其他电脑上查看时请确认已安装微软雅黑，或用 PDF 查看嵌入字体的版本。

