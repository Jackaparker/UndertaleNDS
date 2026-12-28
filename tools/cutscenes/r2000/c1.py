# Random encounter: Froggit
import typing
if typing.TYPE_CHECKING:
    from tools.CutsceneTypes import *
else:
    from CutsceneTypes import *

HP = 30
LOW_HP = 5

SPAREABLE = FlagOffsets.BATTLE_FLAGS + 0
MOOD = FlagOffsets.BATTLE_FLAGS + 1    # 0 - normal, 1 - flattered, 2 - scared
RANDOM = FlagOffsets.BATTLE_FLAGS + 2

HEAD = Target(TargetType.SPRITE, 0)
LEGS = Target(TargetType.SPRITE, 1)


def say(c: Cutscene, text_id: int, x=95, y=88):
    c.dialogue_left_align(text_id, x, y,
                          Target(TargetType.NULL), "", "",
                          type_sound="SND_TXT1.wav")
    c.wait(WaitTypes.DIALOGUE)


def narrate(c: Cutscene, text_id: int):
    say(c, text_id, 27, 20)  # above the enemy, there's more space


def random_choice(c: Cutscene, actions):
    """Runs one of the actions, chosen at random"""
    ends = []
    c.random_flag(RANDOM, len(actions))
    for i, action in enumerate(actions):
        c.cmp_flag(RANDOM, "==", i)
        skip = c.jump_if_not()
        action()
        ends.append(c.jump())
        c.bind(skip)
    for end in ends:
        c.bind(end)


def make_spareable(c: Cutscene):
    c.set_flag(SPAREABLE, 1)
    c.set_enemy_spare(0, 100)


def cutscene(c: Cutscene):
    c.player_control(False)
    c.load_texture("room_sprites/spr_exc")
    c.load_sprite_relative(5, -13, -1, Target(TargetType.PLAYER))
    c.play_sfx("snd_b.wav")
    c.wait(WaitTypes.FRAMES, 40)
    c.unload_sprite(-1)
    c.unload_texture(-1)

    c.start_battle([Enemy(2, HP, 4, 1, 3, BattleAttackIds.FROGGIT_FLIES,
                          gold_on_win=2, exp_on_kill=3)],
                   0, 61, 63, 134, 75)
    c.wait(WaitTypes.EXIT)

    c.start_bgm("mus_battle1.wav", True)
    c.load_texture("battle/spr_froghead")
    c.load_texture("battle/spr_froglegs")
    c.load_sprite(27, 93, -2)
    c.load_sprite(27, 93, -1)
    c.wait(WaitTypes.ENTER)
    c.battle_action(10)

    # == PLAYER'S TURN ==
    loop_start = c.wait(WaitTypes.BATTLE_ACTION)

    c.cmp_enemy_hp(0, "==", 0)
    killed = c.jump_if()

    c.cmp_enemy_hp(0, "<=", LOW_HP)
    healthy = c.jump_if_not()
    make_spareable(c)
    c.bind(healthy)

    c.set_flag(MOOD, 0)
    c.cmp_flag(FlagOffsets.BATTLE_ACTION, "==", BtlActionOff.ACT)
    check = c.jump_if()
    c.cmp_flag(FlagOffsets.BATTLE_ACTION, "==", BtlActionOff.ACT + 1)
    compliment = c.jump_if()
    c.cmp_flag(FlagOffsets.BATTLE_ACTION, "==", BtlActionOff.ACT + 2)
    threaten = c.jump_if()
    c.cmp_flag(FlagOffsets.BATTLE_ACTION, "==", BtlActionOff.FLEE)
    flee = c.jump_if()
    c.cmp_flag(FlagOffsets.BATTLE_ACTION, "==", BtlActionOff.SPARE)
    spare = c.jump_if()
    enemy_turn_jumps = [c.jump()]

    c.bind(check)
    narrate(c, 20)
    enemy_turn_jumps.append(c.jump())

    c.bind(compliment)
    narrate(c, 21)
    c.set_flag(MOOD, 1)
    make_spareable(c)
    enemy_turn_jumps.append(c.jump())

    c.bind(threaten)
    narrate(c, 22)
    c.set_flag(MOOD, 2)
    make_spareable(c)
    enemy_turn_jumps.append(c.jump())

    c.bind(flee)
    c.random_flag(RANDOM, 2)
    c.cmp_flag(RANDOM, "==", 0)
    enemy_turn_jumps.append(c.jump_if())
    c.play_sfx("snd_escaped.wav")
    c.exit_battle(won=False)
    fled = c.jump()

    c.bind(spare)
    c.cmp_flag(SPAREABLE, "==", 1)
    enemy_turn_jumps.append(c.jump_if_not())
    c.stop_bgm()
    c.exit_battle(won=True)
    spared = c.jump()

    # == ENEMY'S TURN ==
    for jump in enemy_turn_jumps:
        c.bind(jump)

    c.cmp_flag(MOOD, "==", 1)
    flattered = c.jump_if()
    c.cmp_flag(MOOD, "==", 2)
    scared = c.jump_if()
    random_choice(c, [lambda i=i: say(c, i) for i in (10, 11, 12, 13)])
    attack_jumps = [c.jump()]
    c.bind(flattered)
    say(c, 14)
    attack_jumps.append(c.jump())
    c.bind(scared)
    say(c, 15)
    for jump in attack_jumps:
        c.bind(jump)

    random_choice(c, [
        lambda: c.set_enemy_attack(0, BattleAttackIds.FROGGIT_FLIES),
        lambda: c.set_enemy_attack(0, BattleAttackIds.FROGGIT_LEAP)])
    c.start_battle_attacks()
    c.wait(WaitTypes.BATTLE_ATTACK)

    c.cmp_enemy_hp(0, "<=", LOW_HP)
    not_low = c.jump_if_not()
    c.battle_action(16)
    c.jump(dst=loop_start)
    c.bind(not_low)
    c.cmp_flag(SPAREABLE, "==", 1)
    not_spareable = c.jump_if_not()
    c.battle_action(15)
    c.jump(dst=loop_start)
    c.bind(not_spareable)
    random_choice(c, [lambda i=i: c.battle_action(i) for i in (11, 12, 13, 14)])
    c.jump(dst=loop_start)

    # == KILLED ==
    c.bind(killed)
    c.stop_bgm()
    c.set_animation(HEAD, "kill")
    c.set_animation(LEGS, "kill")
    c.play_sfx("snd_vaporized.wav")
    c.wait(WaitTypes.FRAMES, 40)
    c.unload_sprite(-1)
    c.unload_sprite(-1)
    c.mod_flag(FlagOffsets.RUINS_KILLS, 1)
    c.exit_battle(won=True)

    # == BACK IN THE ROOM ==
    c.bind(fled)
    c.bind(spared)
    c.wait(WaitTypes.EXIT)
    c.start_bgm("mus_ruins.wav", True)
