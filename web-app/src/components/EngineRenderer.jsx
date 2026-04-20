import { useEffect } from "react";

const REMOTE_SDK_DIR = "/sdk";
const SDK_SCRIPTS = [
  "RealBIMWeb.js",
  "BlackHole3D.js",
  "RealBIMWeb.preload.js",
  "mpegts.js"
];

function readStoredValue(key) {
  try {
    return window.localStorage.getItem(key);
  } catch (_error) {
    return "";
  }
}

function buildBootConfig() {
  const params = new URLSearchParams(window.location.search);
  const legacyEngineData = (params.get("engineData") || readStoredValue("grain_demo_engine_data") || "").toLowerCase();
  const dataSource = (
    params.get("dataSource") ||
    legacyEngineData ||
    readStoredValue("grain_demo_data_source") ||
    "platform"
  ).toLowerCase();
  const sdkBase = (params.get("sdkBase") || readStoredValue("grain_demo_sdk_base") || REMOTE_SDK_DIR).trim() || REMOTE_SDK_DIR;

  return {
    sdkDir: sdkBase,
    sdkSource: /^https?:\/\//i.test(sdkBase) ? "remote" : "local",
    commonUrl: "",
    localDataSetPath: "/grain_model",
    platformDataSetConfigUrl: "/blackhole_complete_params.json",
    preferOfficialDataSet: dataSource === "official",
    requestedDataSource: dataSource,
    fallbackDataSet: {
      dataSetId: "res_qxsy",
      resourcesAddress: "https://demo.bjblackhole.com/default.aspx?dir=url_res03&path=res_qxsy",
      useTransInfo: false
    }
  };
}

function ensurePreloadLink(href) {
  if (document.head.querySelector(`link[rel="preload"][href="${href}"]`)) {
    return;
  }
  const link = document.createElement("link");
  link.rel = "preload";
  link.as = "fetch";
  link.href = href;
  link.crossOrigin = "anonymous";
  document.head.appendChild(link);
}

function loadScript(src) {
  return new Promise((resolve, reject) => {
    const existingScript = document.querySelector(`script[src="${src}"]`);
    if (existingScript) {
      if (existingScript.dataset.loaded === "true") {
        resolve();
        return;
      }
      existingScript.addEventListener("load", resolve, { once: true });
      existingScript.addEventListener("error", reject, { once: true });
      return;
    }

    const script = document.createElement("script");
    script.src = src;
    script.async = false;
    script.addEventListener(
      "load",
      () => {
        script.dataset.loaded = "true";
        resolve();
      },
      { once: true }
    );
    script.addEventListener("error", reject, { once: true });
    document.body.appendChild(script);
  });
}

function writeBootError(error) {
  const statusNode = document.getElementById("engineStatus");
  if (!statusNode) {
    return;
  }
  const failedSrc = error?.target?.src || "未知资源";
  statusNode.textContent = `引擎状态：SDK资源加载失败（${failedSrc}）`;
}

export default function EngineRenderer() {
  useEffect(() => {
    const bootConfig = buildBootConfig();
    window.__BH_ENGINE_BOOT__ = bootConfig;

    ensurePreloadLink(`${bootConfig.sdkDir}/RealBIMWeb.wasm`);
    ensurePreloadLink(`${bootConfig.sdkDir}/assets.bin`);
    ensurePreloadLink(`${bootConfig.sdkDir}/assets1.bin`);

    if (!window.__BH_ENGINE_BOOT_PROMISE__) {
      window.__BH_ENGINE_BOOT_PROMISE__ = (async () => {
        for (const fileName of SDK_SCRIPTS) {
          await loadScript(`${bootConfig.sdkDir}/${fileName}`);
        }
        await loadScript("/demo_script.js");
      })().catch((error) => {
        writeBootError(error);
        throw error;
      });
    }

    window.__BH_ENGINE_BOOT_PROMISE__.catch(() => {
    });
  }, []);

  return (
    <div className="engine-bg" id="scene">
      <canvas id="bhCanvas" tabIndex="1" />
      <div className="weather-overlay" id="weatherOverlay" />
    </div>
  );
}
