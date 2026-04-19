"""
===== 使用说明 =====
请在浏览器中打开任意一个 BlackHole 分享链接，等模型加载出来后:
1. 按 F12 打开开发者工具
2. 切换到 Console（控制台）标签
3. 粘贴以下代码并回车:

------- 复制以下内容 -------
(function(){
  var cfg = {};
  if(window.BlackHole3D && window.BlackHole3D.Model) {
    var ids = window.BlackHole3D.Model.getAllDataSetId();
    cfg.dataSetIds = [];
    for(var i=0;i<ids.size();i++) cfg.dataSetIds.push(ids.get(i));
  }
  // 检查 Vue 或 React 状态
  var app = document.querySelector('#app')||document.querySelector('[data-v-app]');
  if(app && app.__vue_app__) {
    try {
      var store = app.__vue_app__.config.globalProperties.$store;
      if(store) cfg.storeState = JSON.parse(JSON.stringify(store.state));
    } catch(e) {}
  }
  // 检查所有全局变量
  var globals = {};
  for(var k in window) {
    try {
      if(k.indexOf('share')!==-1||k.indexOf('Share')!==-1||k.indexOf('bh')!==-1||k.indexOf('BH')!==-1||k.indexOf('config')!==-1) {
        globals[k] = typeof window[k];
      }
    } catch(e){}
  }
  cfg.globals = globals;
  // 检查请求拦截
  cfg.performance = performance.getEntriesByType('resource').filter(function(r){return r.name.indexOf('engine')!==-1||r.name.indexOf('share')!==-1||r.name.indexOf('Resource')!==-1}).map(function(r){return r.name});
  console.log('=== 配置提取结果 ===');
  console.log(JSON.stringify(cfg, null, 2));
  return cfg;
})();
------- 复制以上内容 -------

4. 将控制台输出的 JSON 复制

或者，更简单的方法:
1. 打开分享链接
2. 按 F12 -> Network 标签
3. 刷新页面
4. 在 Network 中搜索 "share" 或 "bim"
5. 找到返回 JSON 数据的请求
6. 复制其 Response 内容给我
"""
print(__doc__)
