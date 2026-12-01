# -*- coding: utf-8 -*-
"""检查导视牌实际落位：牌面高度、文字对齐、是否贴墙。"""
import os
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "guide_check.txt")
lines = []


def L(s):
    lines.append(str(s))
    print("[GC] " + str(s))


les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/ThirdPerson/Lvl_Keep")

plates, texts = [], []
for a in eas.get_all_level_actors():
    label = str(a.get_actor_label())
    if label.startswith("导视牌_"):
        plates.append(a)
    elif label.startswith("导视字_"):
        texts.append(a)

L("牌面 %d 块，主文字 %d 个" % (len(plates), len(texts)))
for a in sorted(plates, key=lambda x: str(x.get_actor_label())):
    loc = a.get_actor_location()
    sc = a.get_actor_scale3d()
    rot = a.get_actor_rotation()
    L("%-16s loc=(%6.1f,%6.1f,%6.1f) size=(%.2f,%.2f,%.2f) yaw=%6.1f 底=%.2f"
      % (str(a.get_actor_label()), loc.x, loc.y, loc.z,
         sc.x, sc.y, sc.z, rot.yaw, loc.z - sc.z * 50.0))

sample = texts[0] if texts else None
if sample:
    c = sample.get_component_by_class(unreal.TextRenderComponent)
    for prop in ("horizontal_alignment", "vertical_alignment", "world_size"):
        try:
            L("%s = %s" % (prop, c.get_editor_property(prop)))
        except Exception as e:
            L("%s 读取失败 %r" % (prop, e))
    L("样本文本 = %r" % c.get_editor_property("text"))
    b = sample.get_actor_bounds(False)
    L("样本文本 bounds origin=(%.1f,%.1f,%.1f) extent=(%.1f,%.1f,%.1f)"
      % (b[0].x, b[0].y, b[0].z, b[1].x, b[1].y, b[1].z))

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
