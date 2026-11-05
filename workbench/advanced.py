"""Editable geometry adapted from the reference collection."""
from math import cos, sin, pi, hypot

SPECS = [
    ("infinity","routes","双环迭代互证","进阶 · 双环交叉 · 实验模拟反馈",
     "实验校准与模型预测交替迭代，经独立工况验证",
     ["实验校准","模型预测","独立验证"],
     ["同步表征界面状态","输出可观测量","检验预测偏差与边界"],"结构复刻参考 02_06 / 14_02 · 双环与中央交换节点"),
    ("isometric","routes","等距立体分层","进阶 · 三层箱体 · 多尺度架构",
     "从观测数据到机制推断，再到系统工况验证",
     ["系统验证层","机制推断层","数据观测层"],
     ["工况边界与评价判据","跨尺度变量及相互作用","表征、仿真与元数据"],"结构复刻参考 16_01 / 21_02 · 层板、接口与纵向支撑"),
    ("evidence-board","slides","多面板证据墙","进阶 · 研究问题 · 原图与指标对照",
     "用三组可追溯证据定位界面变化与传输限制",
     ["结构变化","动力学信号","工况差异"],
     ["替换为界面表征图","替换为原始动力学图","替换为独立对照图"],"布局复刻参考 01_01 / 13_01 · 图位均为示意，使用时替换"),
    ("matrix","routes","问题—任务—验收矩阵","进阶 · 模块群 · 多轨并行 · 集中验收",
     "三个研究任务沿同一套指标汇合到验证平台",
     ["材料筛选","机制解析","工况验证"],
     ["候选结构与样品库","关键变量与观测量","对照工况与失效边界"],"布局复刻参考 01_01 / 06_02 · 并行支路、验证总线与落点"),
]

def draw(key, v, block, label, primary, accent, pale):
    white, ink, grey, gold = "#FFFFFF", "#203238", "#B6C9C6", "#957133"
    def rect(x,y,w,h,color):
        block(x,y,w,h,color)
    def pill(x,y,w,h,text,fill=primary,color=white,size=18):
        block(x,y,w,h,fill,text,size,color,"center",True,"round")
    def txt(x,y,w,h,text,size=17,color=ink,bold=False):
        label(x,y,w,h,text,size,color,"center",bold)
    def path(points,color):
        x,y=min(a for a,b in points),min(b for a,b in points)
        w,h=max(a for a,b in points)-x,max(b for a,b in points)-y
        block(x,y,w,h,color,kind=tuple((a-x,b-y) for a,b in points))
    def line(x1,y1,x2,y2,color=grey,width=3):
        d=hypot(x2-x1,y2-y1)
        a,b=(y2-y1)*width/(2*d),(x2-x1)*width/(2*d)
        path([(x1-a,y1+b),(x2-a,y2+b),(x2+a,y2-b),(x1+a,y1-b)],color)
    def arr(x,y,w,h,kind="right",color=primary):
        block(x,y,w,h,color,kind=kind)
    def ribbon(y,text):
        pill(54,y,1172,34,text,primary,white,17)

    if key=="infinity":
        for x,name in [(54,"输入条件"),(1014,"输出判据")]:
            pill(x,237,212,35,name)
            for i,t in enumerate(("工况与边界","可比较观测量","阶段检查点")):
                pill(x,299+i*68,212,40,t,pale,ink,15)
        for i in range(3):
            y=319+i*68
            line(266,y,304,y)
            line(976,y,1014,y)
        for cx, color, phase in ((478,primary,0),(802,accent,pi)):
            for k in range(4):
                start=phase+k*pi/2+.045
                end=phase+(k+1)*pi/2-.05
                angles=[start+(end-start)*i/20 for i in range(21)]
                outer=[(cx+175*cos(a),419+134*sin(a)) for a in angles]
                inner=[(cx+133*cos(a),419+99*sin(a)) for a in reversed(angles)]
                path(outer+inner,color)
                x,y=cx+154*cos(end),419+117*sin(end)
                dx,dy=-sin(end),cos(end)
                path([(x+16*dx,y+16*dy),(x-9*dx-13*dy,y-9*dy+13*dx),
                      (x-9*dx+13*dy,y-9*dy-13*dx)],color)
        for i,k in enumerate("ab"):
            x=347+i*324
            pill(x,380,262,36,v[k],pale,ink,23)
            txt(x,425,262,52,v["d"+k],16)
        path([(640,353),(700,419),(640,485),(580,419)],white)
        path([(640,360),(692,419),(640,478),(588,419)],gold)
        txt(592,392,96,54,"交换\n校准",15,white,True)
        arr(627,486,26,66,"down",gold)
        pill(370,559,540,45,v["c"]+" · "+v["dc"],primary,white,19)

    elif key=="isometric":
        pill(54,241,175,37,"尺度 / 支撑")
        arr(105,302,58,268,"up",primary)
        for i,k in enumerate("abc"):
            y=244+i*117
            x=325
            path([(x,y+37),(x+77,y),(x+639,y),(x+570,y+37)],pale)
            path([(x,y+37),(x+570,y+37),(x+570,y+89),(x,y+89)],primary)
            path([(x+570,y+37),(x+639,y),(x+639,y+51),(x+570,y+89)],ink)
            for j in range(3):
                q=x+92+j*143
                path([(q,y+26),(q+24,y+11),(q+126,y+11),(q+102,y+26)],grey)
                line(q+29,y+19,q+103,y+19,white,2)
            txt(x+17,y+42,240,43,v[k],22,white,True)
            line(x+250,y+46,x+250,y+79,white,1)
            txt(x+261,y+43,290,42,v["d"+k],16,white)
            pill(54,y+54,175,33,("系统","机制","数据")[i],pale,ink,15)
            line(230,y+70,x-10,y+70)
            line(965,y+45,1003,y+45)
            pill(1004,y+25,222,42,("评价输出","关键接口","基础输入")[i],pale,ink,16)
            if i<2:
                arr(607,y+91,28,24,"up",accent)
        ribbon(595,"体系输出  /  证据溯源 · 接口核对 · 工况判定")

    elif key=="evidence-board":
        pill(54,236,137,33,"证据链",primary,white,16)
        pill(202,236,1024,33,"观测信号  →  对照条件  →  科学判断",pale,primary,17)
        for i,k in enumerate("abc"):
            x=54+i*397
            rect(x,282,378,266,pale)
            pill(x,282,378,36,f"0{i+1}    "+v[k],primary,white,18)
            rect(x+11,327,356,153,white)
            if i==0:
                for j in range(3):
                    for m in range(4):
                        a,b=x+92+m*51+j*11,346+j*27
                        path([(a,b+8),(a+14,b),(a+30,b+8),(a+16,b+16)],primary if (j+m)%2 else grey)
            elif i==1:
                pts=[(x+57,425),(x+104,413),(x+154,418),(x+214,375),(x+269,383),(x+321,349)]
                for a,b in zip(pts,pts[1:]):
                    line(*a,*b,accent,4)
                line(x+57,439,x+324,439)
                line(x+57,350,x+57,439)
            else:
                for j,h in enumerate((34,63,46,83,55,70)):
                    rect(x+72+j*41,434-h,23,h,primary if j%2 else grey)
                line(x+60,434,x+325,434)
            txt(x+12,445,354,29,"示意图位 · 无真实数据",13,accent,True)
            txt(x+7,486,364,55,v["d"+k],18,ink)
        ribbon(567,"对照与判读  /  样本条件  ·  单位与误差  ·  结论适用范围")

    else:
        pill(54,237,1172,38,"核心问题  /  任务接口与统一验证边界")
        for i,k in enumerate("abc"):
            x=72+i*398
            arr(x+158,277,28,24,"down",accent)
            rect(x,305,340,206,pale)
            pill(x,305,340,38,f"任务 0{i+1}  ·  "+v[k])
            pill(x+13,354,110,31,"研究对象",white,primary,15)
            pill(x+130,354,196,31,"关键方法 / 产出",white,primary,15)
            txt(x+12,392,316,68,v["d"+k],19)
            for j,t in enumerate(("输入","执行","产出")):
                xx=x+15+j*107
                path([(xx,468),(xx+82,468),(xx+97,482),(xx+82,496),(xx,496),(xx+12,482)],primary if j!=1 else accent)
                txt(xx+5,467,83,29,t,14,white,True)
            line(x+170,511,x+170,545)
        line(242,545,1038,545,primary,5)
        arr(624,546,32,35,"down",accent)
        ribbon(588,"共同验收  /  独立对照 · 重复性 · 失效边界")
