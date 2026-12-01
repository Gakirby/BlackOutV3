# -*- coding: utf-8 -*-
"""测试导入系统黑体并用 TextRender 显示中文。"""
import os
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "probe_font2.txt")
lines = []


def L(s):
    lines.append(str(s))
    print("[F2] " + str(s))


SRC = "C:/Windows/Fonts/simhei.ttf"
DEST = "/Game/Fonts"

font = None
try:
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", SRC)
    task.set_editor_property("destination_path", DEST)
    task.set_editor_property("destination_name", "F_Hei")
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("automated", True)
    task.set_editor_property("save", True)
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    tools.import_asset_tasks([task])
    font = unreal.load_asset(DEST + "/F_Hei")
    L("导入结果: %r" % (font,))
except Exception as e:
    L("导入失败: %r" % e)

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(0, 0, 0),
                               unreal.Rotator(0, 0, 0))
c = a.get_component_by_class(unreal.TextRenderComponent)
c.set_text("灰冠庄园")
c.set_world_size(40.0)

if font:
    for name in ("font", "text_render_font"):
        try:
            c.set_editor_property(name, font)
            L("设置字体成功 property=%s" % name)
            break
        except Exception as e:
            L("设置字体 %s 失败 %r" % (name, e))
    try:
        m = font.get_editor_property("composite_font")
        L("composite_font=%r" % (m,))
    except Exception as e:
        L("读 composite_font 失败 %r" % e)

a.set_actor_rotation(unreal.Rotator(0, 180, 0), False)
b = a.get_actor_bounds(False)[1]
L("中文 extent=(%.1f,%.1f,%.1f)  期望宽度≈4*40=160" % (b.x, b.y, b.z))

for al in (unreal.HorizTextAligment.EHTA_CENTER,):
    try:
        c.set_editor_property("horizontal_alignment", al)
        L("对齐设置成功 %s" % al)
    except Exception as e:
        L("对齐失败 %r" % e)
try:
    c.set_editor_property("vertical_alignment",
                          unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    L("垂直对齐成功")
except Exception as e:
    L("垂直对齐失败 %r" % e)

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
