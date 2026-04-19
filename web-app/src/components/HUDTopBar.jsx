import React, { useState, useEffect } from 'react';

export default function HUDTopBar() {
  const [time, setTime] = useState('');

  useEffect(() => {
    const updateTime = () => {
      const now = new Date();
      setTime(now.toLocaleTimeString('zh-CN', { hour12: false }));
    };
    updateTime();
    const timer = setInterval(updateTime, 1000);
    return () => clearInterval(timer);
  }, []);

  return (
    <header className="hud-topbar">
      <div className="hud-brand">
        <div className="brand-logo">LK</div>
        <div>
          <div className="brand-name">粮库数字孪生驾驶舱</div>
          <div className="brand-sub">智能监控 · 实时管理</div>
        </div>
      </div>
      <nav className="hud-nav" id="menuTree">
        <a className="hud-tab active" data-main="dashboard" href="#dashboard">驾驶舱总览</a>
        <a className="hud-tab" data-main="storage" href="#storage">仓储监测</a>
        <a className="hud-tab" data-main="device" href="#device">设备运维</a>
        <a className="hud-tab" data-main="security" href="#security">安防联动</a>
        <a className="hud-tab" data-main="api" href="#api">接口联调</a>
      </nav>
      <div className="hud-meta">
        <span className="hud-clock" id="hudClock">{time}</span>
        <span className="meta-chip" id="roamStatus">静态视角</span>
        <span className="meta-chip">管理员</span>
      </div>
    </header>
  );
}
