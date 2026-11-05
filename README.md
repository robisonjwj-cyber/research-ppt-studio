# Research PPT Studio

用于中文科研汇报、论文综合阅读和基金技术路线图的 Codex Skill，配套本地可视化工作台。

- 浏览布局并选择整套风格。
- 为每一页分配模板，支持页码范围及单页覆盖。
- 在本地编辑结构示例并导出原生可编辑 PPTX。
- 将多篇论文整理为带图源、数据条件和演讲备注的汇报。
- 从基金申请书提取任务依赖与验证关系，制作技术路线图。

## 快速开始

需要 Python 3.9+。在项目根目录执行：

```powershell
py -3 -m pip install -r requirements.txt
py -3 -B workbench/open_workbench.py
```

也可双击“启动科研PPT工作台.cmd”。首次打开会生成 11 款自制结构示例，全部支持原生 PPTX 导出。服务仅监听 127.0.0.1:8767。若端口冲突，手动运行 `py -3 -B workbench/server.py --port 8768 --open`。

## 在 Codex 中使用

将项目文件夹放入个人 skills 目录并命名为 `research-ppt-studio`，重新加载技能。调用 `$research-ppt-studio`，先在工作台选择风格，再把选择结果复制回聊天。

示例请求：

> 用这三篇论文做 15 分钟中文组会汇报，提取原图和关键结果，并标明测试条件与出处。

> 根据这份国自然申请书提取任务、依赖和验证关系，输出一张可编辑的技术路线图 PPTX。

这些文献理解与整套 PPT 制作由 Codex 执行。工作台负责选版式、生成需求清单和本地结构示例导出。

## 每页采用不同模板

在“应用范围”选择“指定页排版”，输入 `1、3、5-8` 并点击模板。重复分配后复制全部清单回聊天。指定页覆盖整套默认，同页后选覆盖前选。刷新前请复制尚未保存的清单。

## 导入本地图库

### 原生 PPTX 模板

工作台支持将一整套原生 PPTX 的每页加入样式选择。Windows 安装 PowerPoint 后执行：

```powershell
py -3 -B workbench/import_native.py "PPTX 文件夹"
```

模板原稿保留完整可编辑对象、母版与版式，工作台同时提供每页的真实渲染预览。选择结果包含原稿与源页码，下载按钮提供原始整套 PPTX。

本私有仓库的 [原生模板资源包](https://github.com/robisonjwj-cyber/research-ppt-studio/releases/tag/native-templates-2026-11-05) 包含 10 套、169 页。下载后解压到 workbench 目录，形成 native_templates 子目录。资源独立于源码分发，遵循各模板的原始使用授权。

### 截图分层图库

本仓库附带自制示例。可将自己有权使用的图库放在本机，再运行：

```powershell
py -3 -B workbench/import_library.py "本地图库文件夹"
```

图库目录需要 catalog.json。每条 items 记录包含 id、group、title、native、text、patches，每款对应 `<id>.webp`、`<id>-render.webp` 和 `<id>.pptx`。id 使用 `13_03-2` 这样的数字编号。导入前会校验全部素材，已存在的图库会保留并提示。个人图库与生成文件在 Git 中默认忽略。

## 检查

```powershell
py -3 -B -m unittest discover -s workbench -v
node --check workbench/reconstructions.js
```

完整操作见 Skill 与 references。其他科研技能是按需使用的增强能力，基础工作台可独立运行。

## License

源码和自制几何示例采用 MIT。导入素材的权利归属见 THIRD_PARTY.md。

