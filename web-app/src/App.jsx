import React from 'react';
import EngineRenderer from './components/EngineRenderer';
import HUDTopBar from './components/HUDTopBar';

function App() {
  return (
    <div style={{ position: 'fixed', top: 0, left: 0, width: '100vw', height: '100vh', overflow: 'hidden' }}>
      
      {/* ── 全屏 3D 场景 (iframe) ── */}
      <EngineRenderer />

      {/* ── HUD 覆盖层 ── */}
      <div className="hud" id="app" style={{ position: 'absolute', top: 0, left: 0, width: '100%', height: '100%', pointerEvents: 'none', zIndex: 10 }}>
        <div style={{ pointerEvents: 'auto' }}>
          <HUDTopBar />
        </div>

        {/* LEFT PANEL */}
        <aside className="hud-left" id="hudLeft" style={{ pointerEvents: 'auto' }}>
          <div className="hud-panel">
            <div className="hud-panel-title">核心指标</div>
            <div className="kpi-stack">
              <div className="kpi"><span className="kpi-icon">📦</span><span className="kpi-label">总库存量</span><span className="kpi-value">-</span></div>
              <div className="kpi"><span className="kpi-icon">📡</span><span className="kpi-label">在线设备</span><span className="kpi-value">-</span></div>
              <div className="kpi"><span className="kpi-icon">⚠️</span><span className="kpi-label">异常告警</span><span className="kpi-value alert">-</span></div>
            </div>
          </div>
        </aside>

        {/* RIGHT PANEL */}
        <aside className="hud-right" id="hudRight" style={{ pointerEvents: 'auto' }}>
          <div className="hud-panel" id="warehouseDetail">
            <div className="hud-panel-title">仓房详情</div>
            <div className="detail-grid">
              <div>仓房</div><div>-</div>
              <div>粮温(°C)</div><div>-</div>
              <div>湿度(%)</div><div>-</div>
            </div>
          </div>
        </aside>

        {/* BOTTOM BAR */}
        <div className="hud-bottom" id="hudBottom" style={{ pointerEvents: 'auto' }}>
          <div className="hud-bottom-top">
            <div className="strip-label">全仓储运行状态</div>
          </div>
          <div className="warehouse-map" id="warehouseMap"></div>
        </div>
      </div>

    </div>
  );
}

export default App;
