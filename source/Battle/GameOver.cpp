#include "Battle/GameOver.hpp"
#include "Cutscene/Dialogue.hpp"
#include "Engine/Engine.hpp"
#include "Formats/utils.hpp"
#include "Room/Camera.hpp"
#include "Room/InGameMenu.hpp"
#include "Room/Player.hpp"
#include "Room/Room.hpp"
#include "Save.hpp"

bool globalRespawnPending = false;

static void waitFrames(int frames) {
    for (int i = 0; i < frames; i++)
        Engine::tick();
}

void runGameOver(s32 heartX, s32 heartY) {
    constexpr int kShards = 4;
    constexpr s32 kGravity = 14;
    const s32 shardVel[kShards][2] = {{-400, -500}, {350, -650}, {-180, -800}, {560, -350}};

    Audio2::WAV breakSnd, shatterSnd;
    breakSnd.load("snd_break1.wav");
    shatterSnd.load("snd_break2.wav");

    {
        Engine::Texture heartTex, brokenTex, shardTex;
        heartTex.loadPath("spr_heartsmall");
        brokenTex.loadPath("battle/heartbreak");
        shardTex.loadPath("battle/heartshards");

        Engine::Sprite heart(Engine::Allocated3D);
        heart.loadTexture(heartTex);
        heart._wx = heartX;
        heart._wy = heartY;
        heart.setShown(true);
        waitFrames(50);
        heart.setShown(false);

        Engine::Sprite broken(Engine::Allocated3D);
        broken.loadTexture(brokenTex);
        broken._wx = heartX - (((brokenTex.getWidth() - heartTex.getWidth()) / 2) << 8);
        broken._wy = heartY - (((brokenTex.getHeight() - heartTex.getHeight()) / 2) << 8);
        broken.setShown(true);
        breakSnd.play();
        waitFrames(75);
        broken.setShown(false);

        shatterSnd.play();
        Engine::Sprite shards[kShards];
        s32 vel[kShards][2];
        for (int i = 0; i < kShards; i++) {
            shards[i].setAllocationMode(Engine::Allocated3D);
            shards[i].loadTexture(shardTex);
            shards[i]._wx = heartX;
            shards[i]._wy = heartY;
            shards[i].setShown(true);
            vel[i][0] = shardVel[i][0];
            vel[i][1] = shardVel[i][1];
        }
        for (int frame = 0; frame < 110; frame++) {
            for (int i = 0; i < kShards; i++) {
                shards[i]._wx += vel[i][0];
                shards[i]._wy += vel[i][1];
                vel[i][1] += kGravity;
                if (shards[i]._wy > 200 << 8)
                    shards[i].setShown(false);
            }
            Engine::tick();
        }
    }

    FILE* f = fopen("nitro:/data/game_over.txt", "rb");
    if (f) {
        std::string text;
        text.resize(str_len_file(f, '\0'));
        fread(&text[0], text.size(), 1, f);
        fclose(f);
        size_t namePos = text.find("%s");
        if (namePos != std::string::npos)
            text.replace(namePos, 2, globalSave.name);
        DialogueCentered dialogue(text, "SND_TXT1.wav", "fnt_maintext.font", 4,
                                  Engine::textMain, Engine::Allocated3D);
        do {
            Engine::tick();
        } while (!dialogue.update());
    }
    Engine::textMain.clear();
    setBrightness(3, -16);
}

void respawnFromSave() {
    globalRespawnPending = false;
    if (globalSave.saveExists)
        globalSave.loadData();
    else
        globalSave.clear(PLAYER_RESET);

    globalRoom = std::make_unique<Room>(globalSave.lastSavedRoom);
    globalPlayer->_playerSpr._wx = globalRoom->_spawnX << 8;
    globalPlayer->_playerSpr._wy = globalRoom->_spawnY << 8;
    globalPlayer->setPlayerControl(true);
    globalInGameMenu.show(false);
    globalCamera._manual = false;
    globalCamera.updatePosition(true);
    globalPlayer->draw();
    globalRoom->draw();

    for (int timer = kRoomChangeFadeFrames; timer >= 0; timer--) {
        Engine::tick();
        setBrightness(3, (-16 * timer) / kRoomChangeFadeFrames);
    }
}
