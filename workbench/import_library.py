"""Import a user-owned local library into a clean workbench installation."""
import argparse
import json
from pathlib import Path
import re
import shutil
import tempfile

def import_library(source, destination):
    source = source.resolve()
    destination = destination.resolve()
    if destination.exists():
        raise ValueError("目标图库已存在，请使用新的安装目录导入。")
    catalog = json.loads((source/"catalog.json").read_text(encoding="utf8"))
    items = catalog.get("items")
    if not isinstance(items,list) or not items:
        raise ValueError("图库 catalog.json 缺少 items。")
    paths = ["catalog.json"]
    seen = set()
    for item in items:
        key = item.get("id","")
        if not re.fullmatch(r"\d{2}_\d{2}-\d",key) or key in seen:
            raise ValueError("图库编号无效或重复。")
        seen.add(key)
        for field in ("group","title","native","text","patches"):
            if field not in item:
                raise ValueError(f"{key} 缺少 {field}。")
        for suffix in (".webp","-render.webp",".pptx"):
            name = key+suffix
            asset = source/name
            if not asset.is_file() or asset.is_symlink():
                raise ValueError("缺少有效素材 "+name)
            paths.append(name)
    destination.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="library-import-",dir=destination.parent) as stage:
        staged = Path(stage)/"reconstructions"
        staged.mkdir()
        for name in paths:
            shutil.copy2(source/name, staged/name)
        staged.rename(destination)
    return len(items)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("source",type=Path,help="包含 catalog.json、预览和 PPTX 的本地图库文件夹")
    args=parser.parse_args()
    try:
        count=import_library(args.source,Path(__file__).with_name("reconstructions"))
    except (ValueError,OSError) as exc:
        parser.exit(1,str(exc)+"\n")
    print(f"已导入 {count} 款，请刷新工作台。")
