# web-app 结构说明

这个目录现在是粮库数字孪生前端的 Vite 入口，职责已经拆成三层：

- `index.html`
  - 只负责挂载 React 根节点，不再直接堆整页静态 DOM。
- `src/App.jsx`
  - 负责渲染 HUD 页面骨架和所有 `demo_script.js` 需要的 DOM 节点。
- `src/components/EngineRenderer.jsx`
  - 负责 BlackHole SDK 的启动配置、外部脚本加载和场景 `canvas` 容器。
- `public/demo_script.js`
  - 继续承载现阶段最完整的引擎接入、模型加载、业务 mock、接口联调和交互逻辑。

## 为什么这样调整

之前目录里同时存在两套入口：

- React 入口：`src/main.jsx -> src/App.jsx`
- 静态入口：`index.html + public/demo_script.js`

这样会造成两类问题：

- 本地运行时看到的是静态页，但 `src/` 代码并没有真正生效。
- `src/components/EngineRenderer.jsx` 还是旧的 `iframe` 方案，和当前正式的 SDK `canvas` 接入方式不一致。

现在已经统一为：

- Vite/React 负责页面结构
- BlackHole SDK 仍由现有脚本接管
- 运行结果和代码入口保持一致

## 本地运行

在当前目录执行：

```bash
npm install
npx vite --host 127.0.0.1 --port 5173
```

打开：

```text
http://127.0.0.1:5173/
```

可选参数：

```text
http://127.0.0.1:5173/?dataSource=platform
http://127.0.0.1:5173/?dataSource=official
http://127.0.0.1:5173/?dataSource=local
```
