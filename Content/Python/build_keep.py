# -*- coding: utf-8 -*-
"""
在编辑器里生成「灰冠庄园 V3 · 双枢纽版」白盒（不需要编译，纯 Python）。

用法（编辑器内）：Tools > Execute Python Script > 选本文件
用法（命令行）：
  UnrealEditor-Cmd.exe <uproject> -run=pythonscript -script="<本文件>" -nullrhi -unattended

注意：运行前请关闭打开本工程的编辑器窗口，否则 .umap 被锁、保存会静默失败。
"""
import json
import math
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
BOXES_JSON = os.path.join(HERE, "keep_boxes.json")
NEW_LEVEL = "/Game/ThirdPerson/Lvl_Keep"
UMAP_PATH = os.path.abspath(os.path.join(
    HERE, "..", "ThirdPerson", "Lvl_Keep.umap"))

# 出生点：看守木屋内，朝北（门在北墙，正对石桥）
SPAWN_LOC = unreal.Vector(7100.0, 1000.0, 140.0)
SPAWN_ROT = unreal.Rotator(pitch=0.0, yaw=90.0, roll=0.0)

MESH_PATHS = {
    "cube": "/Engine/BasicShapes/Cube.Cube",
    "cylinder": "/Engine/BasicShapes/Cylinder.Cylinder",
    "cone": "/Engine/BasicShapes/Cone.Cone",
}

_report = []


def L(msg):
    _report.append(str(msg))
    try:
        print("[KEEP] " + str(msg))
    except Exception:
        pass


def flush_report():
    try:
        with open(os.path.join(HERE, "keep_report.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(_report))
    except Exception:
        pass


def sub(cls):
    return unreal.get_editor_subsystem(cls)


def build_boxes(eas, mat):
    with open(BOXES_JSON, encoding="utf-8") as f:
        boxes = json.load(f)
    L("读取体块：%d" % len(boxes))

    meshes = {}
    for shape, path in MESH_PATHS.items():
        m = unreal.load_asset(path)
        if m:
            meshes[shape] = m
        else:
            L("警告：基本体缺失 %s（%s），回退 Cube" % (shape, path))
    if "cube" not in meshes:
        L("FATAL：连 Cube 都加载不到")
        return 0

    ok = 0
    bad = []
    for item in boxes:
        label, x, y, z, sx, sy, sz, folder = item[:8]
        shape = item[8] if len(item) > 8 else "cube"
        rot = item[9] if len(item) > 9 else [0, 0, 0]
        try:
            a = eas.spawn_actor_from_class(
                unreal.StaticMeshActor, unreal.Vector(x, y, z),
                unreal.Rotator(pitch=rot[0], yaw=rot[1], roll=rot[2]))
            if a is None:
                bad.append(label)
                continue
            comp = a.static_mesh_component
            comp.set_static_mesh(meshes.get(shape, meshes["cube"]))
            if mat:
                comp.set_material(0, mat)
            a.set_actor_label(label)
            a.set_actor_scale3d(unreal.Vector(sx, sy, sz))
            if folder:
                a.set_folder_path(unreal.Name(folder))
            ok += 1
        except Exception as e:
            bad.append(label)
            L("  失败 %s: %r" % (label, e))
    L("生成体块：%d / %d" % (ok, len(boxes)))
    if bad:
        L("失败清单（前 10）：%s" % bad[:10])
    return ok


def light(eas, cls, loc, rot, label, intensity=None, color=None, radius=None):
    try:
        a = eas.spawn_actor_from_class(cls, loc, rot)
        if a is None:
            return None
        a.set_actor_label(label)
        a.set_folder_path(unreal.Name("Light"))
        try:
            comp = a.light_component
            if intensity is not None:
                comp.set_intensity(intensity)
            if color is not None:
                comp.set_light_color(unreal.LinearColor(*color))
            if radius is not None:
                comp.set_editor_property("attenuation_radius", radius)
        except Exception:
            pass
        return a
    except Exception as e:
        L("灯光 %s 失败: %r" % (label, e))
        return None


def build_lighting(eas):
    # 下午偏西的太阳：从广场与货运院的开口斜切进去，环廊会有长影
    light(eas, unreal.DirectionalLight, unreal.Vector(0, 0, 3000),
          unreal.Rotator(pitch=-40.0, yaw=125.0, roll=0.0), "太阳",
          5.0, (1.0, 0.88, 0.74, 1.0))
    light(eas, unreal.SkyLight, unreal.Vector(0, 0, 2000), unreal.Rotator(0, 0, 0),
          "天光", 1.3, (0.58, 0.68, 0.86, 1.0))
    light(eas, unreal.SkyAtmosphere, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0), "大气")
    light(eas, unreal.ExponentialHeightFog, unreal.Vector(0, 0, 300),
          unreal.Rotator(0, 0, 0), "高度雾")

    warm = [
        ("火_木屋",     (7100, 1100, 200),    700.0,  700.0),
        ("火_门楼",     (7100, 3900, 300),   1500.0, 1200.0),
        ("火_广场篝火", (7600, 6200, 150),   2600.0, 1800.0),
        ("火_R2军械廊", (11600, 8200, 450),  1200.0, 1100.0),
        ("火_R5篝火",   (8700, 8850, 940),   2200.0, 1500.0),
        ("火_R6窑炉",   (10000, 10000, 1050), 1600.0, 1400.0),
        ("火_R7卫队台", (12800, 10000, 1250), 1600.0, 1400.0),
        ("火_R8绞盘",   (13000, 11600, 1580), 1600.0, 1300.0),
        ("火_B议事厅",  (9000, 12000, 1750),  2200.0, 1700.0),
        ("火_返程塔底", (6800, 8600, 250),    900.0, 1000.0),
        ("火_返程塔顶", (6600, 9000, 1650),   700.0,  900.0),
        ("火_L1库口",   (4400, 5600, 250),   1100.0, 1100.0),
        ("火_巷",       (5100, 4800, 250),    600.0,  700.0),
    ]
    for name, (px, py, pz), intent, rad in warm:
        light(eas, unreal.PointLight, unreal.Vector(px, py, pz), unreal.Rotator(0, 0, 0),
              name, intent, (1.0, 0.64, 0.32, 1.0), rad)

    under = [
        ("U_L2环廊",  (5000, 5200, -100),  900.0, 1000.0),
        ("U_L2北带",  (5000, 6800, -100),  700.0,  900.0),
        ("U_L3弯廊",  (3800, 6200, -400),  800.0, 1000.0),
        ("U_LA军械库", (2300, 7200, -400),  800.0, 1000.0),
        ("U_L5井底",  (5000, 6000, -700),  700.0,  800.0),
        ("U_L5通道",  (4350, 5700, -700),  500.0,  700.0),
        ("U_L6档案库", (6300, 5400, -700), 1000.0, 1200.0),
        ("U_服务梯底", (5200, 4000, -700),  600.0,  900.0),
        ("U_服务梯中", (5200, 2600, -300),  500.0,  900.0),
    ]
    for name, (px, py, pz), intent, rad in under:
        light(eas, unreal.PointLight, unreal.Vector(px, py, pz), unreal.Rotator(0, 0, 0),
              name, intent, (1.0, 0.70, 0.44, 1.0), rad)

    # L4 陷阱侧殿：冷蓝光，和全图的暖光拉开（危险预告）
    for i, (px, py) in enumerate([(2400, 5200), (3200, 4400)]):
        light(eas, unreal.PointLight, unreal.Vector(px, py, -760),
              unreal.Rotator(0, 0, 0), "U_L4蓝火_%d" % i,
              1100.0, (0.30, 0.55, 1.0, 1.0), 1100.0)
    light(eas, unreal.PointLight, unreal.Vector(2600, 5000, -700),
          unreal.Rotator(0, 0, 0), "U_L4补光", 500.0, (0.6, 0.7, 1.0, 1.0), 1300.0)

    # Boss 房：两盏高吊光，打双排柱的长影
    for i, px in enumerate((10000, 12400)):
        light(eas, unreal.PointLight, unreal.Vector(px, 14000, 1900),
              unreal.Rotator(0, 0, 0), "Boss_吊光_%d" % i,
              2400.0, (1.0, 0.76, 0.54, 1.0), 1900.0)
    # 最远端 POI：奖励近光 + 高空信标光，与入口及前庭暖光同色形成目标呼应。
    light(eas, unreal.PointLight, unreal.Vector(11200, 14870, 1700),
          unreal.Rotator(0, 0, 0), "POI_圣物近光",
          4200.0, (1.0, 0.58, 0.16, 1.0), 1500.0)
    light(eas, unreal.PointLight, unreal.Vector(11200, 14900, 3300),
          unreal.Rotator(0, 0, 0), "POI_远冠信标光",
          6500.0, (1.0, 0.68, 0.24, 1.0), 3000.0)
    L("灯光完成")


def build_spawn(eas):
    try:
        ps = eas.spawn_actor_from_class(unreal.PlayerStart, SPAWN_LOC, SPAWN_ROT)
        ps.set_actor_label("PlayerStart_看守木屋")
        L("出生点：%s" % ps.get_actor_location())
    except Exception as e:
        L("出生点失败: %r" % e)


def build_poi_marker(eas):
    """Visible final-goal label; geometry and reward remain editable basic shapes."""
    try:
        a = eas.spawn_actor_from_class(
            unreal.TextRenderActor, unreal.Vector(11200, 14880, 1760),
            unreal.Rotator(pitch=0.0, yaw=-90.0, roll=0.0))
        comp = a.get_component_by_class(unreal.TextRenderComponent)
        comp.set_text("GREYCROWN RELIC")
        comp.set_text_render_color(unreal.Color(255, 196, 92, 255))
        comp.set_world_size(34.0)
        a.set_actor_label("POI_最终奖励标识")
        a.set_folder_path(unreal.Name("POI"))
        L("最终 POI 标识完成")
    except Exception as e:
        L("POI 标识失败（不影响几何）: %r" % e)


GUIDE_JSON = os.path.join(HERE, "guide_signs.json")


def _nocollide_box(eas, mesh, mat, loc, scale, yaw, label, folder):
    """无碰撞的基本体：导视板不参与任何碰撞，保证不会重新堵住路线。"""
    a = eas.spawn_actor_from_class(
        unreal.StaticMeshActor, loc, unreal.Rotator(pitch=0.0, yaw=float(yaw), roll=0.0))
    if a is None:
        return None
    comp = a.static_mesh_component
    comp.set_static_mesh(mesh)
    if mat:
        comp.set_material(0, mat)
    try:
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    except Exception as e:
        L("导视碰撞关闭失败 %s: %r" % (label, e))
    a.set_actor_scale3d(unreal.Vector(*scale))
    a.set_actor_label(label)
    if folder:
        a.set_folder_path(unreal.Name(folder))
    return a


def _board_text(eas, text, loc, yaw, size, color, label, folder="Guide"):
    try:
        a = eas.spawn_actor_from_class(
            unreal.TextRenderActor, loc,
            unreal.Rotator(pitch=0.0, yaw=float(yaw), roll=0.0))
        if a is None:
            return None
        comp = a.get_component_by_class(unreal.TextRenderComponent)
        comp.set_text(text)
        comp.set_text_render_color(unreal.Color(*color))
        comp.set_world_size(float(size))
        try:
            comp.set_editor_property(
                "horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            comp.set_editor_property(
                "vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception:
            pass
        a.set_actor_label(label)
        a.set_folder_path(unreal.Name(folder))
        return a
    except Exception as e:
        L("文字 %s 失败: %r" % (label, e))
        return None


def build_guide(eas, mat):
    """14 块编号流程牌 + 出生点总览牌。全部无碰撞，只做视觉引导。"""
    if not os.path.exists(GUIDE_JSON):
        L("缺少 guide_signs.json，跳过导视")
        return 0
    with open(GUIDE_JSON, encoding="utf-8") as f:
        data = json.load(f)

    try:
        cube = unreal.load_asset(MESH_PATHS["cube"])
    except Exception:
        cube = None

    size = data["size"]
    w, h, t = size["w"], size["h"], size["t"]
    plate_h = size["z"] * 100.0        # 牌面中心离地高度（cm）
    post_h = size["post"] * 100.0      # 立柱高度（cm）
    depth = 5.5                        # 文字离牌面（cm）

    made = 0
    for s in data["signs"]:
        x, y = s["x"], s["y"]
        yaw = s["yaw"]
        floor = s["z"]
        color = s["color"]
        ang = math.radians(yaw)
        nx, ny = math.cos(ang), math.sin(ang)

        def at(dx, dz):
            return unreal.Vector(x + nx * dx, y + ny * dx, floor + dz)

        # 立柱 + 双面牌面（cm 坐标，尺度仍为米制倍数）
        _nocollide_box(eas, cube, mat, at(0.0, post_h / 2.0),
                       (0.14, 0.14, post_h / 100.0), yaw,
                       "导视柱_%s" % s["id"], "GuidePost")
        _nocollide_box(eas, cube, mat, at(0.0, plate_h),
                       (t, w, h), yaw, "导视牌_%s" % s["id"], "GuideSign")

        head = "%s  %s" % (s["id"], s["tag"])
        for side in (1, -1):
            yaw_side = yaw if side > 0 else yaw + 180.0
            _board_text(eas, head, at(depth * side, plate_h + 16.0), yaw_side,
                        34.0, color, "导视字_%s_%d" % (s["id"], side))
            _board_text(eas, s["hint"], at(depth * side, plate_h - 26.0), yaw_side,
                        18.0, color, "导视副_%s_%d" % (s["id"], side))
        made += 1

    # 出生点总览牌：一眼看到 01→14 分成四段
    bd = data["board"]
    bx, by, bz, byaw = bd["x"], bd["y"], bd["z"], bd["yaw"]
    bang = math.radians(byaw)
    bnx, bny = math.cos(bang), math.sin(bang)

    def bat(dx, dz):
        return unreal.Vector(bx + bnx * dx, by + bny * dx, bz + dz)

    _nocollide_box(eas, cube, mat, bat(0.0, bd["bz"]),
                   (0.08, bd["bw"] / 100.0, bd["bh"] / 100.0), byaw,
                   "导视_总览牌", "GuideSign")
    cream = (245, 240, 228, 255)
    gold = (255, 206, 108, 255)
    for side in (1, -1):
        yaw_side = byaw if side > 0 else byaw + 180.0
        _board_text(eas, bd["title"], bat(depth * side, bd["bz"] + 53.0),
                    yaw_side, 21.0, cream, "总览_标题_%d" % side)
        for i, line in enumerate(bd["lines"]):
            _board_text(eas, line, bat(depth * side, bd["bz"] + 16.0 - i * 30.0),
                        yaw_side, 15.0, gold, "总览_行%d_%d" % (i, side))
    L("导视完成：%d 块编号牌 + 出生点总览牌（全部无碰撞）" % made)
    return made


def build_wayfinding(eas):
    """Minimal no-collision signs for whitebox route testing."""
    signs = [
        ("导视_01门楼", "01  GATE >", (7100, 1540, 230), -90),
        ("导视_02右翼", "02  ASCENT >", (9450, 5600, 260), 180),
        ("导视_03货运院", "03  UP", (11150, 6920, 180), -90),
        ("导视_04军械廊", "04  EAST >", (12300, 8250, 460), 180),
        ("导视_05环廊", "05  GALLERY >", (13400, 7920, 700), -90),
        ("导视_06上层", "06  UPPER KEEP", (9800, 7900, 830), -90),
        ("导视_06窑炉东门", "06  EAST >", (11100, 9650, 1040), 180),
        ("导视_07绞盘", "07  WINCH >", (12500, 10500, 1300), -90),
        ("导视_08返程", "08  RETURN TOWER", (7150, 10950, 1680), 90),
        ("导视_09地下", "09  KEY: DOWN", (5680, 5800, 260), 0),
        ("导视_09库口下梯", "09  DOWN", (4550, 6400, 180), -90),
        ("导视_10钥匙", "10  KEY", (6500, 5000, -740), -90),
        ("导视_11服务梯", "11  SERVICE EXIT", (5550, 4500, -700), 90),
        ("导视_12第二程", "12  RETURN TOWER", (6600, 7900, 260), -90),
        ("导视_13Boss", "13  BOSS >", (10200, 13100, 1760), -90),
        ("导视_14圣坛", "14  RELIC >", (11200, 14720, 1760), -90),
    ]
    for label, text, loc, yaw in signs:
        try:
            a = eas.spawn_actor_from_class(
                unreal.TextRenderActor, unreal.Vector(*loc),
                unreal.Rotator(pitch=0.0, yaw=float(yaw), roll=0.0))
            comp = a.get_component_by_class(unreal.TextRenderComponent)
            comp.set_text(text)
            comp.set_text_render_color(unreal.Color(238, 224, 190, 255))
            comp.set_world_size(24.0)
            a.set_actor_label(label)
            a.set_folder_path(unreal.Name("Guide"))
        except Exception as e:
            L("导视 %s 失败（不影响碰撞）: %r" % (label, e))
    L("白盒导视完成")


def main():
    L("=" * 52)
    L("engine = " + unreal.SystemLibrary.get_engine_version())

    les = sub(unreal.LevelEditorSubsystem)
    eas = sub(unreal.EditorActorSubsystem)

    try:
        if unreal.EditorAssetLibrary.does_asset_exist(NEW_LEVEL):
            les.load_level(NEW_LEVEL)
            n = 0
            for a in list(eas.get_all_level_actors()):
                eas.destroy_actor(a)
                n += 1
            L("关卡已存在，清空旧 actor：%d" % n)
        else:
            created = les.new_level(NEW_LEVEL)
            L("新建关卡 %s -> %s" % (NEW_LEVEL, created))
    except Exception as e:
        L("准备关卡失败: %r" % e)

    world = sub(unreal.UnrealEditorSubsystem).get_editor_world()
    L("当前 world = %s" % (world.get_name() if world else "None"))

    mat = unreal.load_asset("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial")
    build_boxes(eas, mat)
    build_lighting(eas)
    build_spawn(eas)
    build_poi_marker(eas)
    build_guide(eas, mat)

    L("场景 actor 总数 = %d" % len(eas.get_all_level_actors()))
    t0 = time.time()
    try:
        les.save_current_level()
        # 保存可能因文件被锁而静默失败（Error Code 32），必须核对 mtime
        if os.path.exists(UMAP_PATH):
            age = time.time() - os.path.getmtime(UMAP_PATH)
            if time.time() - t0 >= 0 and age < 600:
                L("关卡已保存（已核对文件时间戳，age=%.0fs）" % age)
            else:
                L("*** 保存疑似失败：.umap 未更新（age=%.0fs）。"
                  "请检查是否有编辑器正开着本工程！***" % age)
        else:
            L("*** 保存失败：.umap 不存在。请检查编辑器占用！***")
    except Exception as e:
        L("保存失败: %r" % e)
    L("完成")
    flush_report()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        L("FATAL:\n" + traceback.format_exc())
        flush_report()
