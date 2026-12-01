# -*- coding: utf-8 -*-
"""重新加载 Lvl_Keep，做点测校验：门窗洞 / 各层地板 / 竖井 / 服务梯 / 出生点"""
import json
import os
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
LEVEL = "/Game/ThirdPerson/Lvl_Keep"
OUT = os.path.join(HERE, "keep_verify.txt")
_lines = []


def L(s):
    _lines.append(str(s))
    try:
        print("[VERIFY] " + str(s))
    except Exception:
        pass


def flush():
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(_lines))


TESTS = [
    ("木屋内应空", 71, 11, 1, False),
    ("木屋北门应通", 71, 15.7, 1.5, False),
    ("桥面应实", 71, 20, -0.25, True),
    ("桥侧缺口应空", 70, 24.8, -0.25, False),
    ("断桥安全残梁应实", 71, 24.8, -0.1, True),
    ("沟底板内应实", 75, 26, -6.2, True),
    ("沟底回身梯应实", 64.5, 26, -3.5, True),
    ("门楼内应空", 71, 39, 1, False),
    ("门楼南门应通", 71, 34.3, 1.5, False),
    ("门楼北门应通", 71, 43.7, 1.5, False),
    ("广场应空", 76, 66, 1, False),
    ("C西门库口应通", 56, 58, 1.5, False),
    ("C单向门应通", 56, 47.5, 1.5, False),
    ("C东门应通", 96, 56, 1.5, False),
    ("C北返程塔门应通", 66, 80, 1.5, False),
    ("C南墙西应实", 59, 44, 3, True),
    ("入口廊应空", 98, 56, 1, False),
    ("R1院内应空", 114, 62, 1, False),
    ("R1_R2宽坡道应实", 111.5, 73, 0.85, True),
    ("R2内应空", 116, 82, 3, False),
    ("R2地板应实", 116, 82, 1.8, True),
    ("R3高台应空", 134, 74, 6, False),
    ("R3西矮墙应实", 128.3, 74, 5.5, True),
    ("R4西环廊板应实", 98, 60, 6.3, True),
    ("R4西环廊上应空", 98, 60, 7.5, False),
    ("R4北环廊板应实", 110, 78, 6.3, True),
    ("R3_R2梯应实", 130, 82.5, 2.8, True),
    ("R3梯井上方应无基座", 130, 82.5, 4.8, False),
    ("R5内应空", 90, 86, 9.5, False),
    ("R5入门梯应实", 97.6, 82, 7.0, True),
    ("R5梯井上方应空", 97.6, 82, 8.0, False),
    ("R6内应空", 100, 100, 9.5, False),
    ("R7入门坡道应实", 118, 96.5, 9.1, True),
    ("R7梯井上方应空", 118, 96.5, 10.5, False),
    ("R7内应空", 128, 100, 12, False),
    ("R8入门坡道应实", 125, 110, 11.8, True),
    ("R8梯井上方应空", 125, 110, 13.5, False),
    ("R8内应空", 130, 118, 15, False),
    ("R2旧实心基座已移除", 116, 84, 0.5, False),
    ("R3主台旧实心基座已移除", 136, 86, 2.0, False),
    ("R5旧实心基座已移除", 90, 85, 4.0, False),
    ("R6旧实心基座已移除", 100, 100, 4.0, False),
    ("R7旧实心基座已移除", 130, 100, 5.0, False),
    ("R8旧实心基座已移除", 130, 118, 7.0, False),
    ("R5主坡上方无整顶", 97.8, 82, 12.0, False),
    ("R6主院上方无整顶", 100, 100, 13.5, False),
    ("R7主路上方无整顶", 126, 100, 16.0, False),
    ("R8主路上方无整顶", 130, 118, 19.0, False),
    ("B议事厅应空", 90, 120, 15, False),
    ("B南门应通", 71.5, 108.3, 15.5, False),
    ("B东门应通", 115.7, 115.5, 15.5, False),
    ("B北门钥匙门应通", 102, 131.7, 15.5, False),
    ("Boss内应空", 112, 140, 15, False),
    ("Boss北门应通", 112, 147.7, 15.5, False),
    ("出口平台应实", 112, 149, 13.8, True),
    ("最终奖励基座应实", 112, 149.3, 14.4, True),
    ("最终奖励互动点应空", 112, 148.3, 15.0, False),
    ("塔底应空", 70, 84, 1, False),
    ("塔跑1应实", 63.7, 88, 3, True),
    ("塔中台应实", 68, 94.6, 6.8, True),
    ("塔跑2应实", 70.7, 88, 10, True),
    ("塔顶台北应实", 68, 94.8, 13.8, True),
    ("塔顶台西应实", 64, 86, 13.8, True),
    ("连廊板应实", 70, 102, 13.8, True),
    ("连廊上应空", 70, 102, 15, False),
    ("塔顶北门应通", 71.5, 95.8, 15.5, False),
    ("塔顶头部空间应空", 67.5, 92, 16.0, False),
    ("L1库口应空", 44, 58, 1, False),
    ("L1井口应空", 50, 60, -0.2, False),
    ("L1井栏应实", 50, 56.8, 0.5, True),
    ("L1_L2梯应实", 43, 65.75, -2.0, True),
    ("L2南带板内应实", 50, 52, -3.2, True),
    ("L2北带板内应实", 50, 70, -3.2, True),
    ("L2井栏应实", 50, 56.8, -2.5, True),
    ("L2_L3梯应实", 43.5, 53, -5.0, True),
    ("L3弯廊应空", 38, 62, -5, False),
    ("LA军械库应空", 24, 74, -5, False),
    ("LA东门应通", 29.8, 66.5, -4.5, False),
    ("L3支路桥应实", 34.5, 64, -6.2, True),
    ("L3_L4梯应实", 34.5, 55, -8.0, True),
    ("L3_L4旧盖板已移除", 34.5, 55, -6.1, False),
    ("L4侧殿应空", 26, 50, -8, False),
    ("L4东门应通", 39.8, 57.5, -7.5, False),
    ("L5通道应空", 43.5, 57, -8, False),
    ("L5井底应空", 50, 60, -8, False),
    ("井底暗门应通", 53, 60.5, -7.5, False),
    ("L6档案库应空", 60, 50, -8, False),
    ("L6南门应通", 55.5, 44.2, -7.5, False),
    ("S底台板内应实", 52, 40, -9.2, True),
    ("S跑1应实", 48.75, 32, -7, True),
    ("S中台应实", 52, 26, -4.7, True),
    ("S跑2应实", 55.25, 32, -3, True),
    ("巷内应空", 51, 48, 1, False),
    ("巷南门应通", 50, 44, 1.5, False),
    ("岩壁南应实", 75, 2, 5, True),
    ("东南岩体应实", 120, 20, 3, True),
    ("西翼废墟应实", 20, 40, 2, True),
]


def main():
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    les.load_level(LEVEL)
    actors = eas.get_all_level_actors()
    L("actor 总数 = %d" % len(actors))

    boxes = []
    ps = []
    for a in actors:
        if isinstance(a, unreal.PlayerStart):
            ps.append(a)
        if not isinstance(a, unreal.StaticMeshActor):
            continue
        # 导视牌是无碰撞装饰，不参与几何真值测试（否则会污染“应空”判定）
        try:
            folder = str(a.get_folder_path())
        except Exception:
            folder = ""
        if folder.startswith("Guide") or str(a.get_actor_label()).startswith("导视"):
            continue
        loc = a.get_actor_location()
        sc = a.get_actor_scale3d()
        boxes.append((a, loc, sc))
    L("体块 = %d，出生点 = %d" % (len(boxes), len(ps)))
    for a in ps:
        L("出生点位置 = %s，朝向 = %s" % (a.get_actor_location(), a.get_actor_rotation()))

    bounds = [a.get_actor_bounds(False) for a, _, _ in boxes]
    xs = [v for origin, extent in bounds for v in (origin.x - extent.x, origin.x + extent.x)]
    ys = [v for origin, extent in bounds for v in (origin.y - extent.y, origin.y + extent.y)]
    zs = [v for origin, extent in bounds for v in (origin.z - extent.z, origin.z + extent.z)]
    L("包络 X %.1f..%.1f  Y %.1f..%.1f  Z %.1f..%.1f cm"
      % (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))

    fails = 0
    spawn_ok = len(ps) == 1
    if spawn_ok:
        rot = ps[0].get_actor_rotation()
        spawn_ok = (abs(rot.pitch) < 0.01 and abs(rot.yaw - 90.0) < 0.01
                    and abs(rot.roll) < 0.01)
    if not spawn_ok:
        fails += 1
    L(("  OK  " if spawn_ok else "  FAIL")
      + " 唯一出生点且朝北（yaw=90）")

    def solid(px, py, pz):
        # Transform into each actor's local space so rotated ramp slabs are
        # tested as their real geometry rather than an unrotated bounding box.
        world_point = unreal.Vector(px * 100, py * 100, pz * 100)
        for a, _, _ in boxes:
            local = a.get_actor_transform().inverse_transform_location(world_point)
            if abs(local.x) < 50.0 and abs(local.y) < 50.0 and abs(local.z) < 50.0:
                return True
        return False

    for name, x, y, z, exp in TESTS:
        got = solid(x, y, z)
        good = got == exp
        if not good:
            fails += 1
        L(("  OK  " if good else "  FAIL") + " %-22s solid=%s（期望 %s）"
          % (name, got, exp))
    total = len(TESTS) + 1
    L("结果：%d / %d 通过%s" % (total - fails, total,
                               "，全部通过" if fails == 0 else "，有失败"))
    flush()


try:
    main()
except Exception:
    L("FATAL:\n" + traceback.format_exc())
    flush()
