# -*- coding: utf-8 -*-
"""探测引擎内可用字体（是否支持中文）以及对齐枚举成员。"""
import os
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "probe_font.txt")
lines = []


def L(s):
    lines.append(str(s))
    print("[F] " + str(s))


try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for root in ("/Engine/EngineFonts", "/Engine/EngineMaterials"):
        try:
            assets = ar.get_assets_by_path(root, recursive=True)
            names = sorted({str(a.asset_name) for a in assets})
            L("%s -> %d: %s" % (root, len(names), names[:40]))
        except Exception as e:
            L("%s 查询失败 %r" % (root, e))
except Exception as e:
    L("AssetRegistry 失败 %r" % e)

try:
    L("HorizTextAligment: " + ", ".join(
        [x for x in dir(unreal.HorizTextAligment) if not x.startswith("_")]))
    L("VerticalTextAligment: " + ", ".join(
        [x for x in dir(unreal.VerticalTextAligment) if not x.startswith("_")]))
except Exception as e:
    L("对齐枚举失败 %r" % e)

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
try:
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(0, 0, 0),
                                   unreal.Rotator(0, 0, 0))
    c = a.get_component_by_class(unreal.TextRenderComponent)
    c.set_text("ABCDEFGH")
    c.set_world_size(40.0)
    a.set_actor_rotation(unreal.Rotator(0, 180, 0), False)
    latin = a.get_actor_bounds(False)[1]
    c.set_text("灰冠庄园号令")
    a.set_actor_rotation(unreal.Rotator(0, 0, 0), False)
    a.set_actor_rotation(unreal.Rotator(0, 180, 0), False)
    cjk = a.get_actor_bounds(False)[1]
    L("latin extent=(%.1f,%.1f,%.1f) cjk extent=(%.1f,%.1f,%.1f)"
      % (latin.x, latin.y, latin.z, cjk.x, cjk.y, cjk.z))
    try:
        L("font of component: %r" % c.get_editor_property("text_render_font"))
    except Exception as e:
        L("读字体失败 %r" % e)
except Exception as e:
    L("文本测试失败 %r" % e)

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
