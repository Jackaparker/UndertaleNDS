#ifndef UNDERTALE_FROGGIT_ATTACKS_HPP
#define UNDERTALE_FROGGIT_ATTACKS_HPP

#include "Battle/BattleAttack.hpp"
#include "Engine/Sprite.hpp"
#include "Engine/Texture.hpp"

namespace BtlAttacks {
    // Three flies that rest, then dart towards the heart
    class FroggitFlies : public BattleAttack {
    public:
        FroggitFlies();
        bool update() override;

    private:
        static constexpr int kFlies = 3;
        static constexpr int kAtk = 4;
        static constexpr int kTotalFrames = 330;
        static constexpr int kRestFrames = 45, kMoveFrames = 35;
        static constexpr s32 kSpeed = 200;  // 24.8 pixels per frame
        int _timer = 0;
        s32 _vel[kFlies][2] = {};
        bool _gone[kFlies] = {};
        Engine::Texture _tex;
        Engine::Sprite _spr[kFlies];
    };

    // A frog crouches in the corner, then leaps across the board
    class FroggitLeap : public BattleAttack {
    public:
        FroggitLeap();
        bool update() override;

    private:
        static constexpr int kAtk = 4;
        static constexpr int kCrouchFrames = 60;
        static constexpr s32 kGravity = 20;
        int _timer = 0;
        s32 _velX = 0, _velY = 0;
        Engine::Texture _tex;
        Engine::Sprite _spr;
    };
}

#endif //UNDERTALE_FROGGIT_ATTACKS_HPP
