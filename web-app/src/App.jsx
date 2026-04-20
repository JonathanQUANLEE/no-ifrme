import EngineRenderer from "./components/EngineRenderer";

function App() {
  return (
    <>
      <EngineRenderer />

      <div className="hud" id="app">
        <header className="hud-topbar">
          <div className="hud-brand">
            <div className="brand-logo">LK</div>
            <div>
              <div className="brand-name">粮库数字孪生驾驶舱</div>
              <div className="brand-sub">智能监控 · 实时管理</div>
            </div>
          </div>

          <nav className="hud-nav" id="menuTree">
            <a className="hud-tab active" data-main="dashboard" href="#dashboard">
              驾驶舱总览
            </a>
            <a className="hud-tab" data-main="storage" href="#storage">
              仓储监测
            </a>
            <a className="hud-tab" data-main="device" href="#device">
              设备运维
            </a>
            <a className="hud-tab" data-main="security" href="#security">
              安防联动
            </a>
            <a className="hud-tab" data-main="api" href="#api">
              接口联调
            </a>
          </nav>

          <div className="hud-meta">
            <span className="hud-clock" id="hudClock"></span>
            <span className="meta-chip" id="roamStatus">
              静态视角
            </span>
            <span className="meta-chip">管理员</span>
          </div>
        </header>

        <aside className="hud-left" id="hudLeft">
          <div className="hud-panel" data-views="dashboard device" data-scene="grain" id="kpiPanel">
            <div className="hud-panel-title">核心指标</div>
            <div className="kpi-stack">
              <div className="kpi">
                <span className="kpi-icon">📦</span>
                <span className="kpi-label">总库存量</span>
                <span className="kpi-value" id="kpiStock">
                  -
                </span>
              </div>
              <div className="kpi">
                <span className="kpi-icon">📡</span>
                <span className="kpi-label">在线设备</span>
                <span className="kpi-value" id="kpiOnline">
                  -
                </span>
              </div>
              <div className="kpi">
                <span className="kpi-icon">⚠️</span>
                <span className="kpi-label">异常告警</span>
                <span className="kpi-value alert" id="kpiAlerts">
                  -
                </span>
              </div>
              <div className="kpi">
                <span className="kpi-icon">📋</span>
                <span className="kpi-label">今日作业</span>
                <span className="kpi-value" id="kpiTodayOps">
                  -
                </span>
              </div>
              <div className="kpi">
                <span className="kpi-icon">🌡️</span>
                <span className="kpi-label">温湿度</span>
                <span className="kpi-value" id="kpiWeather">
                  -
                </span>
              </div>
            </div>
          </div>

          <div className="hud-panel" data-views="dashboard" data-scene="grain">
            <div className="hud-panel-title">粮情趋势</div>
            <canvas id="tempChart" width="300" height="130"></canvas>
          </div>

          <div className="hud-panel" data-views="dashboard device" data-scene="device">
            <div className="hud-panel-title">设备运行状态</div>
            <canvas id="deviceChart" width="300" height="110"></canvas>
          </div>

          <div className="hud-panel hud-collapsible" data-views="dashboard" data-scene="operation">
            <div className="hud-panel-title hud-toggle" data-target="modelPanelBody">
              加载模型列表 <span className="toggle-arrow">▾</span>
            </div>
            <div className="hud-panel-body" id="modelPanelBody">
              <div className="hud-btn-row">
                <button id="usePlatformBtn" type="button">
                  平台模型
                </button>
                <button id="useOfficialBtn" type="button">
                  官方模型
                </button>
                <button id="useLocalBtn" type="button">
                  本地模型
                </button>
              </div>
              <pre id="dataSourcePreview" className="api-preview">
                模型数据源：初始化中
              </pre>
              <div className="model-list" id="modelList"></div>
            </div>
          </div>
        </aside>

        <aside className="hud-right" id="hudRight">
          <div className="hud-panel" data-views="dashboard storage" data-scene="grain" id="warehouseDetail">
            <div className="hud-panel-title">仓房详情</div>
            <div className="detail-grid">
              <div>仓房</div>
              <div id="dName">-</div>
              <div>粮温(°C)</div>
              <div id="dTemp">-</div>
              <div>湿度(%)</div>
              <div id="dHum">-</div>
              <div>气体浓度</div>
              <div id="dGas">-</div>
              <div>粮堆高度(m)</div>
              <div id="dHeight">-</div>
              <div>风机状态</div>
              <div id="dFan">-</div>
              <div>空调状态</div>
              <div id="dAir">-</div>
            </div>
          </div>

          <div className="hud-panel alert-breathing" data-views="dashboard security" data-scene="security">
            <div className="hud-panel-title">安防事件与智能预警</div>
            <div id="alertList" className="alert-list"></div>
          </div>

          <div className="hud-panel hud-collapsible" data-views="dashboard security" data-scene="security">
            <div className="hud-panel-title hud-toggle" data-target="aiPanelBody">
              AI安防联动 <span className="toggle-arrow">▾</span>
            </div>
            <div className="hud-panel-body" id="aiPanelBody">
              <div className="hud-btn-row">
                <button id="simulateAiBtn" type="button">
                  事件模拟
                </button>
                <button id="clearAiBtn" type="button">
                  清空
                </button>
              </div>
              <div className="hud-btn-row">
                <input id="aiApiInput" placeholder="AI接口地址" />
                <button id="startAiApiBtn" type="button">
                  轮询
                </button>
                <button id="stopAiApiBtn" type="button">
                  停止
                </button>
              </div>
              <div id="aiEventList" className="alert-list"></div>
            </div>
          </div>
        </aside>

        <div className="hud-bottom" id="hudBottom">
          <div className="hud-bottom-top">
            <div className="hud-bottom-controls" id="toolbarPanel">
              <select id="quickLocateSelect" defaultValue="">
                <option value="">快速定位仓房</option>
              </select>
              <select id="weatherSelect" defaultValue="sunny">
                <option value="sunny">☀ 晴</option>
                <option value="rain">🌧 雨</option>
                <option value="snow">❄ 雪</option>
                <option value="fog">🌫 雾</option>
              </select>
              <button id="firstPersonBtn" type="button">
                第一人称
              </button>
              <button id="autoRoamBtn" type="button">
                自动巡检
              </button>
              <button id="cutawayBtn" type="button">
                仓顶穿透
              </button>
            </div>
            <div className="strip-label">
              全仓储运行状态 <small>(点击快速定位)</small>
            </div>
          </div>
          <div className="warehouse-map" id="warehouseMap"></div>
        </div>

        <div className="scene-alert-toast" id="sceneAlertToast"></div>
        <div className="engine-status" id="engineStatus">
          引擎状态：初始化中
        </div>
        <div className="scene-nav-pad" id="sceneNavPad" aria-label="模型方位控制">
          <div className="scene-nav-pad__title">视角方位</div>
          <div className="scene-nav-pad__grid">
            <button id="viewNorthBtn" type="button">
              北
            </button>
            <button id="viewTopBtn" type="button">
              俯
            </button>
            <button id="viewOverviewBtn" type="button">
              全
            </button>
            <button id="viewWestBtn" type="button">
              西
            </button>
            <button id="viewHomeBtn" type="button">
              复位
            </button>
            <button id="viewEastBtn" type="button">
              东
            </button>
            <span className="scene-nav-pad__spacer" aria-hidden="true"></span>
            <button id="viewSouthBtn" type="button">
              南
            </button>
            <span className="scene-nav-pad__spacer" aria-hidden="true"></span>
          </div>
        </div>

        <div className="hud-expanded-overlay" id="expandedOverlay">
          <div className="hud-expanded-panel" id="dashboardPanel">
            <div className="hud-expanded-header">
              <h2 id="expandedTitle">接口联调与集成工具</h2>
              <button className="hud-close-btn" id="closeExpandedBtn" type="button">
                ✕ 关闭
              </button>
            </div>

            <div className="hud-expanded-grid">
              <div id="scenePanel" style={{ display: "none" }}></div>

              <div className="chart-card">
                <h3>子系统数据集成联动</h3>
                <div className="api-form">
                  <input id="subsystemApiInput" placeholder="子系统接口地址（可选）" />
                  <select id="subsystemTypeSelect" defaultValue="inout">
                    <option value="inout">出入库系统</option>
                    <option value="storage">仓储作业系统</option>
                    <option value="security">安防系统</option>
                    <option value="mis">业务管理系统</option>
                  </select>
                  <button id="requestSubsystemBtn" type="button">
                    拉取子系统接口
                  </button>
                </div>
                <div id="subsystemList" className="subsystem-list"></div>
                <pre id="subsystemApiPreview" className="api-preview"></pre>
              </div>

              <div className="chart-card">
                <h3>三维视频融合</h3>
                <div className="api-form">
                  <input id="streamUrlInput" placeholder="实时流地址（http/flv/mp4）" />
                  <button id="startStreamBtn" type="button">
                    播放
                  </button>
                  <button id="stopStreamBtn" type="button">
                    停止
                  </button>
                </div>
                <video id="videoFusion" controls muted autoPlay loop>
                  <source
                    src="https://interactive-examples.mdn.mozilla.net/media/cc0-videos/flower.mp4"
                    type="video/mp4"
                  />
                </video>
              </div>

              <div className="chart-card">
                <h3>业务台账穿透</h3>
                <div className="api-form">
                  <input id="ledgerApiInput" placeholder="台账接口地址（可选）" />
                  <button id="loadLedgerBtn" type="button">
                    加载当前仓房台账
                  </button>
                </div>
                <div id="ledgerPanel" className="subsystem-list"></div>
              </div>

              <div className="chart-card card-wide">
                <h3>服务端接口联调</h3>
                <div className="api-form">
                  <input id="apiBaseUrl" placeholder="服务端地址" />
                  <select id="authMode" defaultValue="token">
                    <option value="token">Token认证</option>
                    <option value="client">Client认证</option>
                  </select>
                  <input id="apiToken" placeholder="Token" />
                  <input id="apiClientId" placeholder="ClientId" />
                  <input id="apiSecretKey" placeholder="SecretKey" />
                  <input id="apiUserId" placeholder="UserId" />
                  <button id="buildHeaderBtn" type="button">
                    生成请求头
                  </button>
                  <button id="requestProjectBtn" type="button">
                    项目列表
                  </button>
                  <button id="requestTopDemoBtn" type="button">
                    官方TopDemo
                  </button>
                  <button id="requestTokenBtn" type="button">
                    请求Token
                  </button>
                </div>

                <div className="api-form" style={{ marginTop: "10px" }}>
                  <select id="projectSelect" defaultValue="">
                    <option value="">项目列表（未加载）</option>
                  </select>
                  <button id="loadProjectSceneBtn" type="button">
                    加载所选项目
                  </button>
                </div>

                <textarea
                  id="tokenBodyInput"
                  className="api-textarea"
                  rows="3"
                  placeholder='Token请求体JSON'
                ></textarea>
                <pre id="headerPreview" className="api-preview"></pre>
                <pre id="curlPreview" className="api-preview"></pre>
                <pre id="apiResponsePreview" className="api-preview"></pre>
              </div>
            </div>
          </div>
        </div>

        <div id="pageSubtitle" style={{ display: "none" }}></div>
      </div>
    </>
  );
}

export default App;
