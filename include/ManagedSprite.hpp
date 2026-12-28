//
// Created by cervi on 28/08/2022.
//

#ifndef UNDERTALE_MANAGED_SPRITE_HPP
#define UNDERTALE_MANAGED_SPRITE_HPP

class ManagedSprite;

#include "Engine/Sprite.hpp"
#include "Formats/ROOM_FILE.hpp"

class ManagedSprite {
public:
    explicit ManagedSprite(Engine::AllocationMode alloc) : _spr(alloc) {}
    void load(ROOMSprite const& sprData,
              std::vector<std::shared_ptr<Engine::Texture>>& textures);
    void spawn(s8 textureId, s32 x, s32 y,
               std::vector<std::shared_ptr<Engine::Texture>>& textures);
    void update(bool isRoom);
    void draw(bool isRoom);
    Engine::Sprite _spr;

    u8 _interactAction = 0;
    u16 _cutsceneId = 0;
    u32 _distanceSquared = 0;
    int _closeAnim = 0;
    int _animationId = 0;
    s32 _parallax_x = 1 << 8;
    s32 _parallax_y = 1 << 8;

    // Pushable (interactAction == 4)
    u16 _pushMinX = 0, _pushMaxX = 0, _pushTargetX = 0;
    u16 _pushFlagId = 0;
    u16 _pushTargetCutscene = 0xFFFF;
    u16 _pushInteractCutscene = 0xFFFF;
    bool isPushable() const { return _interactAction == 4; }
    // Collision box in world pixels
    void getBox(s32& x, s32& y, s32& w, s32& h) const;
private:
    void free_();
    std::shared_ptr<Engine::Texture> _texture = nullptr;
};

#endif //UNDERTALE_MANAGED_SPRITE_HPP
