#ifndef UNDERTALE_GAME_OVER_HPP
#define UNDERTALE_GAME_OVER_HPP

#include <nds.h>

// Set when the player dies: the main loop has to call respawnFromSave()
extern bool globalRespawnPending;

// Heart breaking animation and text. heartX, heartY: 24.8 fixed point
void runGameOver(s32 heartX, s32 heartY);
void respawnFromSave();

#endif //UNDERTALE_GAME_OVER_HPP
