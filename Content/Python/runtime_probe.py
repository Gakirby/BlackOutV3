# -*- coding: utf-8 -*-
import os
import time
import unreal

start = time.time()
done = False
lines = ["runtime find-world probe started"]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "runtime_probe.txt")
with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))


def finish(world=None, player=None):
    global done
    if done:
        return
    done = True
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("\n".join(lines))
    try:
        unreal.SystemLibrary.quit_game(player, None, unreal.QuitPreference.QUIT, False)
    except Exception:
        unreal.SystemLibrary.execute_console_command(world, "quit")


def tick(delta):
    if done:
        return
    world = None
    try:
        world = unreal.find_object(None, "/Game/ThirdPerson/Lvl_Keep.Lvl_Keep")
        if world and not any(x.startswith("world=") for x in lines):
            lines.append("world=" + str(world))
    except Exception as e:
        lines.append("find error=" + repr(e))
        finish()
        return
    if world:
        try:
            player = unreal.GameplayStatics.get_player_character(world, 0)
            if player:
                lines.append("player=" + str(player))
                lines.append("location=" + str(player.get_actor_location()))
                finish(world, player)
                return
        except Exception as e:
            lines.append("player error=" + repr(e))
            finish(world)
            return
    if time.time() - start > 10:
        lines.append("timeout; world=" + str(world))
        finish(world)


handle = unreal.register_slate_post_tick_callback(tick)
