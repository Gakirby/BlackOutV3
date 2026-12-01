# -*- coding: utf-8 -*-
"""探测 TextRender 对齐与文字延伸方向。"""
import os
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "probe_guide2.txt")
lines = []


def L(s):
    lines.append(str(s))
    print("[G2] " + str(s))


eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

a = eas.spawn_actor_from_class(unreal.TextRenderActor,
                               unreal.Vector(0, 0, 0),
                               unreal.Rotator(pitch=0, yaw=0, roll=0))
c = a.get_component_by_class(unreal.TextRenderComponent)
c.set_text("ABCDEFGH")
c.set_world_size(40.0)

for name in ["horizontal_alignment", "horiz_alignment", "text_horiz_aligment"]:
    try:
        c.set_editor_property(name, 1)
        L("editor_property %s 可用，值=%s" % (name, c.get_editor_property(name)))
        break
    except Exception as e:
        L("editor_property %s 失败: %r" % (name, e))

try:
    L("enums: " + ", ".join(sorted(
        [x for x in dir(unreal) if "Align" in x or "Alig" in x])))
except Exception as e:
    L("枚举扫描失败 %r" % e)

for yaw in (0, 90, 180, 270):
    a.set_actor_rotation(unreal.Rotator(pitch=0, yaw=yaw, roll=0), False)
    b = a.get_actor_bounds(False)
    o, e2 = b[0], b[1]
    L("yaw=%3d origin=(%.1f,%.1f,%.1f) extent=(%.1f,%.1f,%.1f)"
      % (yaw, o.x, o.y, o.z, e2.x, e2.y, e2.z))

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
