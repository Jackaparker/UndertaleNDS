//
// Created by cervi on 27/08/2022.
//

#ifndef UNDERTALE_ROOM_FILE_HPP
#define UNDERTALE_ROOM_FILE_HPP

#include <nds.h>

struct ROOMHeader {
    char header[4] = {'R', 'O', 'O', 'M'};
    u32 fileSize = 0;

    u32 version = 11;
    static constexpr u32 version_expected = 11;
};

struct ROOMExit {
    u8 exitType = 0; // 0 side, 1 rect
    u16 roomId = 0;
    u16 spawnX = 0, spawnY = 0;
    u16 x = 0, y = 0, w = 0, h = 0;  // rect
    u8 side = 0;  // side 0-3, up, down, left, right
};

struct ROOMExits {
    std::vector<ROOMExit> roomExits;
};

struct ROOMTextures {
    std::vector<std::string> texturePaths;
};

struct ROOMSprite {
    s8 textureId = 0;
    u16 x = 0, y = 0;
    std::string animation;
    u8 interactAction = 0;  // 0 - none, 1 - cutscene, 2 - proximity, 3 - parallax, 4 - pushable

    u16 cutsceneId = 0;  // only when interactAction == 1

    // only when interactAction == 2
    u16 distance = 0;
    std::string closeAnim;

    // only when interactAction == 3
    s32 parallax_x, parallax_y;

    // only when interactAction == 4
    // Solid sprite that the player can push horizontally between minX and
    // maxX. When it reaches targetX, flagId is set to 1 (0 when it leaves) and
    // targetCutscene runs. interactCutscene runs when the player presses A
    // facing it. 0xFFFF means no cutscene.
    u16 pushMinX = 0, pushMaxX = 0, pushTargetX = 0;
    u16 pushFlagId = 0;
    u16 pushTargetCutscene = 0xFFFF;
    u16 pushInteractCutscene = 0xFFFF;
};

struct ROOMSprites {
    std::vector<ROOMSprite> roomSprites;
};

struct ROOMCollider {
    u16 x = 0, y = 0, w = 0, h = 0;
    u8 colliderAction = 0;  // 0 - wall, 1 - cutscene, 2 - interact (wall + cutscene on A)
    bool enabled = true;
    u16 cutsceneId = 0;    // only when colliderAction == 1 or 2
};

struct ROOMColliders {
    std::vector<ROOMCollider> roomColliders;
};

struct ROOMPartCondition {
    u16 flagId = 0;
    u8 cmpOperator = 0;  // Same as cutscene cmp, but bit 4 is flip
    u16 cmpValue = 0;
};

// Random encounters: a fight starts after walking for min + rand(range)
// frames. The first one in each visit has its own values.
struct ROOMEncounters {
    u16 firstMin = 0, firstRange = 0;
    u16 nextMin = 0, nextRange = 0;
    std::vector<u16> cutsceneIds;  // in cutscenes/r2000
};

struct ROOMPart {
    u32 lengthBytes = 0;
    u8 conditionCount = 0;
    ROOMPartCondition* conditions = nullptr;
    std::string roomBg;
    std::string musicBg;
    u8 musicVolume;
    u16 spawnX = 0, spawnY = 0;
    ROOMExits roomExits;
    ROOMTextures roomTextures;
    ROOMSprites roomSprites;
    ROOMColliders roomColliders;
    ROOMEncounters encounters;
};

struct ROOMFile {
    ROOMHeader header;
    u8 partCount = 0;
    ROOMPart* parts = nullptr;
};

#endif //UNDERTALE_ROOM_FILE_HPP
