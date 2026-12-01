# -*- coding: utf-8 -*-
"""探测文本渲染朝向 / 对齐 / 关闭碰撞接口，只读不改关卡。"""
import os
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "probe_guide.txt")
lines = []


def L(s):
    lines.append(str(s))
    print("[GUIDE] " + str(s))


eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

try:
    a = eas.spawn_actor_from_class(unreal.TextRenderActor,
                                   unreal.Vector(0, 0, 0),
                                   unreal.Rotator(pitch=0, yaw=0, roll=0))
    c = a.get_component_by_class(unreal.TextRenderComponent)
    c.set_text("WWWWMMMM")
    c.set_world_size(40.0)
    box = a.get_actor_bounds(False)
    L("yaw0 bounds origin=%s extent=%s" % (box[0], box[1]))
    a.set_actor_rotation(unreal.Rotator(pitch=0, yaw=90, roll=0), False)
    box2 = a.get_actor_bounds(False)
    L("yaw90 bounds extent=%s" % (box2[1],))
    a.destroy()

    attrs = [x for x in dir(c) if "align" in x.lower() or "text" in x.lower()
             or "world_size" in x.lower()]
    L("TextRenderComponent 相关方法: " + ", ".join(sorted(attrs)))
except Exception as e:
    L("TextRender 探测失败: %r" % e)

try:
    L("CollisionEnabled 成员: " + ", ".join(
        [x for x in dir(unreal.CollisionEnabled) if not x.startswith("_")]))
    L("has set_collision_enabled: %s" % hasattr(unreal.StaticMeshComponent,
                                                "set_collision_enabled"))
    L("has SetCollisionEnabled(Upper): %s" % hasattr(unreal.StaticMeshComponent,
                                                     "SetCollisionEnabled"))
except Exception as e:
    L("碰撞枚举探测失败: %r" % e)

try:
    L("HorizontalTextAligment 成员: " + ", ".join(
        [x for x in dir(unreal.HorizontalTextAligment) if not x.startswith("_")]))
    L("VerticalTextAligment 成员: " + ", ".join(
        [x for x in dir(unreal.VerticalTextAligment) if not x.startswith("_")]))
except Exception as e:
    L("对齐枚举探测失败: %r" % e)

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
