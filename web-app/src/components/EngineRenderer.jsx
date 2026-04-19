import React from 'react';

const SCENE_SHARE_URL = "https://engine3.bjblackhole.com/BlackHole/index.html#/shareViews/3a20b7a471de9a8b9dc6a82c3147e085";

export default function EngineRenderer() {
  return (
    <iframe
      id="bh-scene-frame"
      src={SCENE_SHARE_URL}
      title="粮库数字孪生场景"
      style={{
        position: 'absolute',
        top: 0,
        left: 0,
        width: '100%',
        height: '100%',
        border: 'none',
        zIndex: 0,
      }}
      allow="autoplay; fullscreen"
      allowFullScreen
    />
  );
}
