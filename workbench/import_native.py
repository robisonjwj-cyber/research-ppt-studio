"""Register whole native PPTX templates and their individually selectable pages."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from PIL import Image
from pptx import Presentation

def inspect_decks(source):
    jobs=[]
    for index,file in enumerate(sorted(source.glob("*.pptx")),1):
        if file.name.startswith("~$"):
            continue
        deck=Presentation(file)
        if len(deck.slides)==0:
            continue
        key=f"native-{index:02}"
        name=file.stem
        label=name.split("-",1)[0] if name[0].isdigit() else name.replace("PPT模板参考 (2)","学院模板")
        jobs.append(dict(id=key,filename=file.name,title=label,pages=len(deck.slides),
                         sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
    return jobs

def objects(shapes):
    for shape in shapes:
        yield shape
        if shape.shape_type==6:
            yield from objects(shape.shapes)

def page_title(slide,number,height):
    titles=[shape.text.replace("\n"," ").replace("\v"," ").strip()
            for shape in slide.shapes
            if shape.has_text_frame and shape.text.strip() and
            shape.top<height*.3]
    title=next((text for text in titles if 3<=len(text)<=45),"原生版式")
    return f"第 {number:02} 页 · {title}"

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("source",type=Path)
    parser.add_argument("--output",type=Path,default=Path(__file__).with_name("native_templates"))
    args=parser.parse_args()
    source=args.source.resolve()
    output=args.output.resolve()
    if output.exists():
        parser.error("目标目录已存在，请指定新的 --output 目录。")
    jobs=inspect_decks(source)
    if not jobs:
        parser.error("目录中没有可读取的 PPTX。")
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="native-import-",dir=output.parent) as staging:
        stage=Path(staging)
        jobs_file=stage/"jobs.json"
        jobs_file.write_text(json.dumps(jobs,ensure_ascii=False),encoding="utf8")
        script=Path(__file__).with_name("render_native.ps1").read_text(encoding="utf8")
        command="& {\n"+script+"\n} -Jobs $env:RS_NATIVE_JOBS -Source $env:RS_NATIVE_SOURCE -Output $env:RS_NATIVE_OUTPUT\n"
        environment=dict(os.environ,RS_NATIVE_JOBS=str(jobs_file),RS_NATIVE_SOURCE=str(source),
                         RS_NATIVE_OUTPUT=str(stage/"renders"))
        encoded=base64.b64encode(command.encode("utf-16-le")).decode("ascii")
        subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-EncodedCommand",encoded],
                       env=environment,check=True)
        library=stage/"library"
        library.mkdir()
        items=[]
        for job in jobs:
            source_file=source/job["filename"]
            target=library/(job["id"]+".pptx")
            shutil.copy2(source_file,target)
            assert hashlib.sha256(target.read_bytes()).hexdigest()==job["sha256"]
            deck=Presentation(target)
            for number,slide in enumerate(deck.slides,1):
                key=f'{job["id"]}-{number:03}'
                image=Image.open(stage/"renders"/(key+".png"))
                image.convert("RGB").save(library/(key+".webp"),quality=90)
                shapes=list(objects(slide.shapes))
                items.append(dict(id=key,group=job["id"],title=page_title(slide,number,deck.slide_height),
                                  nativeTemplate=True,source=job["filename"],sourcePage=number,
                                  native=sum(shape.shape_type not in (13,17) for shape in shapes),
                                  text=sum(shape.has_text_frame and bool(shape.text.strip()) for shape in shapes),
                                  patches=sum(shape.shape_type==13 for shape in shapes),
                                  preview="/native/"+key+".webp",render="/native/"+key+".webp",
                                  download="/native/"+job["id"]+".pptx"))
        catalog=dict(items=items,groups={job["id"]:job["title"] for job in jobs},decks=jobs)
        (library/"catalog.json").write_text(json.dumps(catalog,ensure_ascii=False,indent=2),encoding="utf8")
        library.rename(output)
    print(f"Imported {len(jobs)} native decks and {len(items)} selectable pages.")

if __name__=="__main__":
    main()
