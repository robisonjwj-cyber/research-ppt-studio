"""Shared scene model for browser preview and native PowerPoint export."""
from html import escape
from io import BytesIO
from textwrap import wrap
from unicodedata import east_asian_width
import advanced

PALETTES = {
    "pine": ["松墨绿", "#115C52", "#B43C35", "#EAF4F0"],
    "ocean": ["深海蓝", "#1B4682", "#B6502E", "#EAF1FA"],
    "brick": ["砖赭红", "#873635", "#7C5416", "#F8EFEB"],
}
INK = "#1D2C32"
MUTED = "#496069"
WHITE = "#FFFFFF"
FIELDS = {"title":"页标题", "claim":"一句话结论 / 问题", "a":"模块 A", "b":"模块 B",
          "c":"模块 C", "da":"A 的证据或方法", "db":"B 的证据或方法",
          "dc":"C 的证据或方法", "foot":"来源 / 验证判据", "unit":"单位 / 汇报场景"}
LIMITS = {"title":32,"claim":60,"a":16,"b":16,"c":16,"da":58,"db":58,"dc":58,"foot":72,"unit":18}

def template(key, group, name, use, claim, labels, details, foot):
    example = dict(zip(("a","b","c","da","db","dc"), (*labels,*details)))
    example.update(title=name, claim=claim, foot=foot, unit="科研汇报 · 结构示例")
    return dict(id=key, group=group, name=name, use=use, example=example)

CATALOG = [dict(template(*spec), advanced=True) for spec in advanced.SPECS] + [
    template("question","slides","科学问题","立项依据 · 矛盾与可检验问题",
             "界面演化是否限制了长期循环稳定性？",
             ["已知现象","知识缺口","待验证假设"],
             ["循环中观察到阻抗变化，需对照原始曲线。","界面成分变化与传输受限的先后关系待定。","通过时间分辨表征与对照组检验。"],"证据位｜阻抗曲线、界面表征与文献定位"),
    template("evidence","slides","结果与证据","组会 · 文献汇报 · 结果解读",
             "先描述观测，再限定机制解释的适用范围",
             ["主要观测","主证据","替代解释"],
             ["在此填写由原始结果支持的一句话。","在 PPT 中替换为原始图，并保留坐标与误差含义。","写明对照、局限及下一步检验。"],"来源位｜文件名 / 图号 / 样本条件"),
    template("tasks","slides","研究内容","申报 · 并列研究任务",
             "从材料筛选、机制识别到工况验证",
             ["候选体系筛选","界面过程识别","工况性能验证"],
             ["产出：候选清单与筛选依据","产出：待检验的机制模型","产出：适用范围及失效边界"],"每项研究内容对应可检查的阶段产出"),
    template("pipeline","routes","阶段递进","技术路线 · 上一阶段产出进入下一阶段",
             "建立从候选体系到稳定性验证的证据链",
             ["材料筛选","机制解析","工况验证"],
             ["输入结构参数\n输出候选清单","结合对照表征\n输出机制假设","开展加速老化\n输出失效边界"],"验证｜独立对照与重复性检验"),
    template("coupling","routes","双支路耦合","技术路线 · 模拟实验互证 · 双向反馈",
             "实验观测约束模型，模型预测指导下一轮实验",
             ["实验观测","机制模型","预测检验"],
             ["获取界面变化线索","对齐可比的观测量","用独立工况验证预测"],"双向耦合｜实验约束模型，模型预测指导实验"),
    template("layers","routes","分层架构","技术路线 · 多尺度 · 底层支撑上层",
             "底层数据支撑机制推断，机制推断约束应用验证",
             ["应用验证层","机制推断层","数据基础层"],
             ["定义工况、边界及通过判据","对齐实验观测与模型变量","规范采样、表征与元数据"],"阅读方向｜自下而上；逐层检查输入与输出"),
    template("converge","routes","多证据收束","技术路线 · 三路证据汇合到共同验证",
             "三类观测汇合后检验同一个机制判断",
             ["结构表征","动力学分析","工况对照"],
             ["定位变化部位","识别速率限制","排查替代解释"],"共同落点｜用独立样本检验收敛判断"),
]

def compose(key, palette, data):
    item = next((t for t in CATALOG if t["id"] == key), None)
    if item is None or palette not in PALETTES or not isinstance(data, dict):
        raise ValueError("模板、配色或字段无效。")
    values = dict(item["example"])
    for field, value in data.items():
        if field not in LIMITS or not isinstance(value, str) or len(value) > LIMITS[field]:
            raise ValueError(f"字段 {field} 内容无效或超长。")
        values[field] = value.strip()
    _, primary, accent, pale = PALETTES[palette]
    shapes = []
    def block(x,y,w,h,fill=None,label="",size=22,color=INK,align="left",bold=False,kind="rect"):
        shapes.append((x,y,w,h,fill,label,size,color,align,bold,kind))
    def label(x,y,w,h,content,size=22,color=INK,align="left",bold=False):
        block(x,y,w,h,None,content,size,color,align,bold)
    def arrow(x,y,w,h,kind="right"):
        block(x,y,w,h,primary,kind=kind)
    def panel(x,y,w,h,index,kicker):
        k = "abc"[index]
        block(x,y,w,h,pale)
        block(x,y,w,55,primary,values[k],24,WHITE,bold=True)
        label(x+8,y+65,w-16,30,kicker,15,primary,bold=True)
        label(x+8,y+97,w-16,h-102,values["d"+k],22)
    block(0,0,1280,720,WHITE)
    block(54,39,52,51,primary,f"{CATALOG.index(item)+1:02}",23,WHITE,"center",True)
    label(118,37,830,54,values["title"],34,primary,bold=True)
    label(954,40,270,45,values["unit"],15,MUTED,"right")
    block(54,102,1172,3,primary)
    block(54,130,1172,86,pale)
    block(54,130,6,86,accent)
    label(72,135,1137,75,values["claim"],28,accent,bold=True)
    if item.get("advanced"):
        advanced.draw(key, values, block, label, primary, accent, pale)
    elif key in ("question","tasks","pipeline","converge"):
        for i,x in enumerate((54,462,870)):
            panel(x,252,356,260 if key=="converge" else 338,i,
                  ("证据 "+str(i+1)) if key in ("question","converge") else f"模块 {i+1:02}")
            if key=="pipeline" and i<2:
                arrow(x+362,387,40,29)
            if key=="converge":
                arrow(x+160,518,36,35,"down")
        if key=="converge":
            block(54,560,1172,43,primary,"独立验证 · 判定共同假设",22,WHITE,"center",True)
    elif key=="evidence":
        panel(54,245,345,181,0,"观察")
        panel(54,434,345,181,2,"解释边界")
        block(425,252,801,338,pale)
        label(447,267,745,54,values["b"],26,primary,bold=True)
        block(454,331,743,237,WHITE,values["db"],23,MUTED,"center")
    elif key=="coupling":
        panel(54,252,345,238,0,"观测量")
        panel(881,252,345,238,1,"预测量")
        label(425,280,430,36,"观测约束模型",19,primary,"center")
        arrow(425,320,430,28)
        arrow(425,389,430,28,"left")
        label(425,420,430,36,"预测指导实验",19,primary,"center")
        arrow(622,497,36,38,"down")
        block(235,545,810,72,primary,values["c"]+"  /  "+values["dc"],20,WHITE,"center")
    else:
        for i,y in enumerate((250,369,488)):
            k="abc"[i]
            block(112,y,1114,86,pale)
            block(112,y,300,86,primary,values[k],24,WHITE,"center",True)
            label(435,y+5,770,76,values["d"+k],22)
            if i < 2:
                arrow(632,y+89,26,27,"up")
        arrow(58,262,37,300,"up")
    block(54,642,1172,2,pale)
    label(54,652,1172,42,values["foot"],16,MUTED)
    return shapes

def arrow_points(x,y,w,h,direction):
    if direction in ("left","right"):
        t=min(w*.45,h*.55)
        points=[(0,h*.28),(w-t,h*.28),(w-t,0),(w,h/2),(w-t,h),(w-t,h*.72),(0,h*.72)]
        return [(x+(w-a if direction=="left" else a), y+b) for a,b in points]
    t=min(h*.45,w*.7)
    points=[(w*.28,0),(w*.72,0),(w*.72,h-t),(w,h-t),(w/2,h),(0,h-t),(w*.28,h-t)]
    return [(x+a,y+(h-b if direction=="up" else b)) for a,b in points]

def fitted_text(label,w,h,size):
    """Keep line breaks and use conservative CJK width for fixed-size boxes."""
    while size > 11:
        lines=[]
        for part in label.splitlines():
            columns=max(1,int((w-24)/size))
            if all(east_asian_width(char) in ("Na","H","N") for char in part):
                columns=int(columns*1.55)
            lines.extend(wrap(part,columns) or [""])
        if len(lines)*size*1.25 <= h:
            return lines,size
        size-=1
    return lines,size

def svg(shapes):
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" role="img">']
    for x,y,w,h,fill,label,size,color,align,bold,kind in shapes:
        if isinstance(kind, tuple) or kind in ("left","right","up","down"):
            vertices = [(x+a,y+b) for a,b in kind] if isinstance(kind,tuple) else arrow_points(x,y,w,h,kind)
            points=" ".join(f"{a},{b}" for a,b in vertices)
            out.append(f'<polygon points="{points}" fill="{fill}"/>')
        elif fill:
            radius = 8 if kind == "round" else 0
            out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}"/>')
        if label:
            pos,anchor={"left":(x+12,"start"),"right":(x+w-12,"end"),"center":(x+w/2,"middle")}[align]
            lines,size=fitted_text(label,w,h,size)
            for i,line in enumerate(lines):
                base=y+h/2+(i-(len(lines)-1)/2)*size*1.22+size*.35
                out.append(f'<text x="{pos}" y="{base}" text-anchor="{anchor}" fill="{color}" font-size="{size}" font-weight="{700 if bold else 400}" font-family="Microsoft YaHei, sans-serif">{escape(line)}</text>')
    return "".join(out)+"</svg>"

def pptx_bytes(shapes):
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.oxml.xmlchemy import OxmlElement
    from pptx.util import Inches, Pt

    def length(px):
        return Inches(px/96)
    def rgb(code):
        return RGBColor.from_string(code[1:])
    ppt=Presentation()
    ppt.slide_width, ppt.slide_height = length(1280),length(720)
    slide=ppt.slides.add_slide(ppt.slide_layouts[6])
    for x,y,w,h,fill,label,size,color,align,bold,kind in shapes:
        if fill:
            if isinstance(kind, tuple):
                path = slide.shapes.build_freeform(*kind[0], scale=length(1))
                path.add_line_segments(kind[1:], close=True)
                shape = path.convert_to_shape(length(x),length(y))
            else:
                shape_type={"rect":MSO_SHAPE.RECTANGLE,"round":MSO_SHAPE.ROUNDED_RECTANGLE,
                            "right":MSO_SHAPE.RIGHT_ARROW,"left":MSO_SHAPE.LEFT_ARROW,
                            "up":MSO_SHAPE.UP_ARROW,"down":MSO_SHAPE.DOWN_ARROW}[kind]
                shape=slide.shapes.add_shape(shape_type,length(x),length(y),length(w),length(h))
                if kind == "round":
                    shape.adjustments[0] = min(.5, 8/min(w,h))
            shape.fill.solid()
            shape.fill.fore_color.rgb=rgb(fill)
            shape.line.fill.background()
        if not label:
            continue
        box=slide.shapes.add_textbox(length(x),length(y),length(w),length(h))
        frame=box.text_frame
        frame.word_wrap=False
        frame.margin_left=frame.margin_right=length(12)
        frame.margin_top=frame.margin_bottom=0
        frame.vertical_anchor=MSO_ANCHOR.MIDDLE
        lines,size=fitted_text(label,w,h,size)
        for i,line in enumerate(lines):
            p=frame.paragraphs[0] if i==0 else frame.add_paragraph()
            p.alignment={"left":PP_ALIGN.LEFT,"center":PP_ALIGN.CENTER,"right":PP_ALIGN.RIGHT}[align]
            p.space_after=Pt(0)
            p.line_spacing=Pt(size*.75*1.22)
            run=p.add_run()
            run.text=line
            run.font.name="Microsoft YaHei"
            run.font.size=Pt(size*.75)
            run.font.bold=bold
            run.font.color.rgb=rgb(color)
            east_asian=OxmlElement("a:ea")
            east_asian.set("typeface","Microsoft YaHei")
            run._r.get_or_add_rPr().append(east_asian)
    out=BytesIO()
    ppt.save(out)
    return out.getvalue()
