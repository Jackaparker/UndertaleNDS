#include "Battle/BattleAttacks/FroggitAttacks.hpp"
#include "Battle/Battle.hpp"
#include "Engine/math.hpp"
#include <cmath>
#include <cstdlib>

namespace BtlAttacks {
    constexpr int kHeartSize = 9;

    // Whether a box (in pixels, relative to the sprite) touches the heart
    static bool touchesHeart(const Engine::Sprite& spr, int x, int y, int w, int h) {
        const auto & heart = globalBattle->_playerSpr;
        return collidesRect((spr._wx >> 8) + x, (spr._wy >> 8) + y, w, h,
                            (heart._wx >> 8) + 1, (heart._wy >> 8) + 1,
                            kHeartSize - 2, kHeartSize - 2);
    }

    FroggitFlies::FroggitFlies() {
        _tex.loadPath("battle/flybullet");
        for (int i = 0; i < kFlies; i++) {
            _spr[i].setAllocationMode(Engine::Allocated3D);
            _spr[i].loadTexture(_tex);
            _spr[i]._layer = 110;
            _spr[i]._wx = (globalBattle->_boardX + 8 + i * (globalBattle->_boardW - 28) / 2) << 8;
            _spr[i]._wy = (globalBattle->_boardY + 2 + rand() % 8) << 8;
            _spr[i].setShown(true);
        }
    }

    bool FroggitFlies::update() {
        int phase = _timer % (kRestFrames + kMoveFrames);
        if (phase == kRestFrames) {
            for (int i = 0; i < kFlies; i++) {
                float dx = (float)(globalBattle->_playerSpr._wx - _spr[i]._wx);
                float dy = (float)(globalBattle->_playerSpr._wy - _spr[i]._wy);
                float len = sqrtf(dx * dx + dy * dy);
                if (len < 1)
                    len = 1;
                // Not all at the same speed, so they spread out
                float speed = (float)(kSpeed - i * 25);
                _vel[i][0] = (s32)(dx / len * speed);
                _vel[i][1] = (s32)(dy / len * speed);
            }
        }
        for (int i = 0; i < kFlies; i++) {
            if (phase >= kRestFrames) {
                _spr[i]._wx += _vel[i][0];
                _spr[i]._wy += _vel[i][1];
            }
            if (!_gone[i] && touchesHeart(_spr[i], 3, 3, 6, 6) &&
                    globalBattle->hurtPlayer(kAtk)) {
                _spr[i].setShown(false);  // each fly only hits once
                _gone[i] = true;
            }
        }
        return ++_timer >= kTotalFrames;
    }

    FroggitLeap::FroggitLeap() : _spr(Engine::Allocated3D) {
        _tex.loadPath("battle/frogbullet");
        _spr.loadTexture(_tex);
        _spr._layer = 110;
        _spr._wx = (globalBattle->_boardX + globalBattle->_boardW - 38) << 8;
        _spr._wy = (globalBattle->_boardY + globalBattle->_boardH - 36) << 8;
        _spr.setShown(true);
        // High leaps are dodged by staying low, low ones by staying high
        _velX = -(480 + rand() % 160);
        _velY = rand() % 2 ? -1050 : -480;
    }

    bool FroggitLeap::update() {
        _timer++;
        if (_timer == kCrouchFrames)
            _spr.setAnimation(_spr.nameToAnimId("leap"));
        if (_timer >= kCrouchFrames) {
            _spr._wx += _velX;
            _spr._wy += _velY;
            _velY += kGravity;
        }
        if (touchesHeart(_spr, 9, 12, 22, 18))
            globalBattle->hurtPlayer(kAtk);
        return _spr._wx < -(40 << 8) || _spr._wy > 192 << 8;
    }
}
