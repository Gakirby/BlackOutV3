# -*- coding: utf-8 -*-
import os
import unreal

lines = []
def L(v):
    lines.append(str(v))

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
les.load_level("/Game/ThirdPerson/Lvl_Keep")
L("UES world methods=" + repr([n for n in dir(ues) if "world" in n.lower()]))
L("ELL world methods=" + repr([n for n in dir(unreal.EditorLevelLibrary) if "world" in n.lower()]))
L("begin doc=" + str(les.editor_request_begin_play.__doc__))
try:
    les.editor_request_begin_play()
    L("begin requested; isPIE=" + str(les.is_in_play_in_editor()))
except Exception as e:
    L("begin error=" + repr(e))
world = None
for owner, name in ((ues, "get_game_world"), (unreal.EditorLevelLibrary, "get_game_world")):
    if hasattr(owner, name):
        try:
            world = getattr(owner, name)()
            L(name + "=" + str(world))
        except Exception as e:
            L(name + " error=" + repr(e))
if world:
    hit = unreal.SystemLibrary.line_trace_single(
        world, unreal.Vector(8200, 5600, 200), unreal.Vector(8200, 5600, -200),
        unreal.TraceTypeQuery.ECC_VISIBILITY, False, [], unreal.DrawDebugTrace.NONE, True)
    L("PIE trace=" + str(hit))
    if hit is not None:
        L("impact=" + str(hit.impact_point) + " actor=" + str(hit.get_actor()))
try:
    les.editor_request_end_play()
    L("end requested")
except Exception as e:
    L("end error=" + repr(e))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "right_wing_probe.txt")
with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print("\n".join(lines))
