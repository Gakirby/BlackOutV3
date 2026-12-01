# -*- coding: utf-8 -*-
"""Runtime third-person traversal test for the right wing, up and back down.

Run with UnrealEditor.exe <project> -game -ExecCmds="py <this file>".
The character is teleported only to the first test point; every route waypoint
after that is reached through actual CharacterMovement input. Nothing is saved.
"""
import math
import os
import sys
import time
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.abspath(os.path.join(HERE, "..", "..", "..", "Tools"))
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)
import keep_route_check

MODE = os.environ.get("KEEP_ROUTE_TEST", "FULL" if os.environ.get("KEEP_FULL_ROUTE") == "1" else "RIGHT")
FULL = MODE == "FULL"
if MODE == "UNDER":
    OUT = os.path.join(HERE, "under_route_runtime.txt")
    LINES = ["UE 运行模式角色跑图：地下钥匙闭环", "仅起点传送，后续为真实角色移动"]
    PHASES = [("地下钥匙闭环", keep_route_check.UNDER[1:])]
    START = keep_route_check.UNDER[0]
    MAX_SECONDS = 180.0
elif FULL:
    P = keep_route_check.P
    OUT = os.path.join(HERE, "full_route_runtime.txt")
    LINES = ["UE 运行模式角色跑图：出生点至最终圣坛完整主路线",
             "只传送至出生点；后续全部由 CharacterMovement 实际移动"]
    PHASES = [
        ("入口", keep_route_check.ENTRY[1:]),
        ("右翼上升", keep_route_check.EAST[1:]),
        ("返程塔下行", keep_route_check.RETURN_DOWN[1:]),
        ("前庭转向地下", [P("库口前庭", 66, 58, 0)]),
        ("地下钥匙闭环", keep_route_check.UNDER[1:]),
        ("地下返回第二程", [P("前庭转向返程塔", 66, 58, 0), P("返程塔前", 66, 76, 0)]),
        ("第二程与最终奖励", keep_route_check.SECOND_ASCENT[1:]),
    ]
    START = keep_route_check.ENTRY[0]
    MAX_SECONDS = 360.0
else:
    OUT = os.path.join(HERE, "right_wing_collision.txt")
    LINES = ["UE 运行模式角色跑图：右翼上行 + 原路返回",
             "只传送至起点；后续全部由 CharacterMovement 实际移动"]
    PHASES = [("右翼上行", keep_route_check.EAST[1:]),
              ("右翼下行", list(reversed(keep_route_check.EAST))[1:])]
    START = keep_route_check.EAST[0]
    MAX_SECONDS = 180.0
TOLERANCE_CM = 45.0
HEIGHT_TOLERANCE_CM = 60.0
STUCK_SECONDS = 4.0

started = time.time()
world = None
player = None
half_height = 90.0
phase_index = 0
waypoint_index = 0
state = "wait"
settle_until = 0.0
last_distance = None
last_progress = time.time()
done = False
handle = None


def write_report():
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(LINES))


def finish(success, message):
    global done
    if done:
        return
    done = True
    LINES.append(("PASS " if success else "FAIL ") + message)
    success_text = {"FULL": "完整主路线实际移动全部通过",
                    "RIGHT": "右翼上下双向实际移动全部通过",
                    "UNDER": "地下钥匙闭环实际移动全部通过"}[MODE]
    LINES.append("结果：" + (success_text if success else "存在阻断，详见上一条"))
    write_report()
    print("\n".join(LINES[-3:]))
    try:
        unreal.SystemLibrary.quit_game(player, None, unreal.QuitPreference.QUIT, False)
    except Exception:
        unreal.SystemLibrary.execute_console_command(world, "quit")


def tick(delta):
    global world, player, half_height, phase_index, waypoint_index
    global state, settle_until, last_distance, last_progress
    if done:
        return
    try:
        if world is None:
            world = unreal.find_object(None, "/Game/ThirdPerson/Lvl_Keep.Lvl_Keep")
            return
        if player is None:
            player = unreal.GameplayStatics.get_player_character(world, 0)
            return
        if state == "wait":
            half_height = player.capsule_component.get_scaled_capsule_half_height()
            player.set_actor_location(
                unreal.Vector(START[1] * 100, START[2] * 100, START[3] * 100 + 130),
                False, True)
            move = player.get_component_by_class(unreal.CharacterMovementComponent)
            if move:
                move.set_editor_property("max_walk_speed", 360.0)
            settle_until = time.time() + 1.2
            state = "settle"
            LINES.append("起点=%s，等待角色落地" % START[0])
            write_report()
            return
        if state == "settle":
            if time.time() >= settle_until:
                state = "walk"
                last_progress = time.time()
                loc = player.get_actor_location()
                LINES.append("落地完成：(%.1f, %.1f, %.1f)" % (loc.x, loc.y, loc.z))
            return
        if state != "walk":
            return
        if time.time() - started > MAX_SECONDS:
            finish(False, "总超时")
            return

        points = PHASES[phase_index][1]
        target = points[waypoint_index]
        loc = player.get_actor_location()
        dx = target[1] * 100 - loc.x
        dy = target[2] * 100 - loc.y
        distance = math.hypot(dx, dy)
        feet_z = loc.z - half_height
        if distance <= TOLERANCE_CM and abs(feet_z - target[3] * 100) <= HEIGHT_TOLERANCE_CM:
            LINES.append("OK   %s / %s，脚底 %.2f m" % (PHASES[phase_index][0], target[0], feet_z / 100))
            waypoint_index += 1
            last_distance = None
            last_progress = time.time()
            write_report()
            if waypoint_index >= len(points):
                if phase_index + 1 >= len(PHASES):
                    finish(True, "%d 个路线目标点全部到达" % sum(len(p[1]) for p in PHASES))
                    return
                phase_index += 1
                waypoint_index = 0
                LINES.append("开始" + PHASES[phase_index][0])
            return

        if last_distance is None or distance < last_distance - 5.0:
            last_distance = distance
            last_progress = time.time()
        elif time.time() - last_progress > STUCK_SECONDS:
            blocker = "未命中"
            try:
                hit = unreal.SystemLibrary.capsule_trace_single(
                    world, loc, unreal.Vector(target[1] * 100, target[2] * 100, loc.z),
                    35.0, half_height, unreal.TraceTypeQuery.ECC_VISIBILITY,
                    False, [], unreal.DrawDebugTrace.NONE, True)
                if hit is not None:
                    try:
                        actor = hit.component.get_owner()
                    except Exception:
                        actor = None
                    if actor:
                        blocker = "%s @ %s" % (actor.get_actor_label(), hit.impact_point)
                    else:
                        blocker = "%s @ %s" % (hit.component, hit.impact_point)
            except Exception as e:
                blocker = "碰撞查询异常 %r" % e
            finish(False, "%s / %s 卡住；目标=(%.1f,%.1f,%.1f)，实际脚底=(%.1f,%.1f,%.1f)，水平距离 %.1f cm；阻挡=%s"
                   % (PHASES[phase_index][0], target[0], target[1], target[2], target[3],
                      loc.x / 100, loc.y / 100, feet_z / 100, distance, blocker))
            return
        if distance > 1.0:
            scale = max(0.35, min(1.0, distance / 120.0))
            player.add_movement_input(unreal.Vector(dx / distance, dy / distance, 0), scale, False)
    except Exception:
        LINES.append(traceback.format_exc())
        finish(False, "运行测试异常")


write_report()
handle = unreal.register_slate_post_tick_callback(tick)
