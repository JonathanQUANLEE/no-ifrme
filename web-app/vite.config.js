import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import https from 'https'
import http from 'http'
import { URL } from 'url'

// Custom plugin: intercepts /bh-engine/* GET requests and forwards them
// as POST to engine3.bjblackhole.com/engineweb/api/autoconvert/EngineRes/RequestEngineRes
// because the engine3 server only accepts POST for this endpoint (GET → 405)
function blackholeEngineProxyPlugin() {
  return {
    name: 'blackhole-engine-proxy',
    configureServer(server) {
      server.middlewares.use('/bh-engine', (req, res) => {
        if (req.method === 'OPTIONS') {
          res.setHeader('Access-Control-Allow-Origin', '*')
          res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
          res.setHeader('Access-Control-Allow-Headers', 'Authorization, Token, Content-Type')
          res.statusCode = 204
          res.end()
          return
        }

        // Build the actual target URL
        // req.url will be like: /api/autoconvert/EngineRes/RequestEngineRes?dir=url_res04&path=xxx
        const targetUrl = new URL(
          'https://engine3.bjblackhole.com/engineweb' + req.url
        )

        const upstreamMethod = 'POST'
        const headers = Object.assign({}, req.headers, {
          'host': targetUrl.hostname,
          'origin': 'https://engine3.bjblackhole.com',
          'referer': 'https://engine3.bjblackhole.com/BlackHole/index.html',
        })

        // Engine resource endpoint accepts POST; strip transfer-specific headers
        // from the browser request before forwarding.
        delete headers['content-length']
        delete headers['Content-Length']

        const options = {
          hostname: targetUrl.hostname,
          port: 443,
          path: targetUrl.pathname + targetUrl.search,
          method: upstreamMethod,
          headers,
          rejectUnauthorized: false,
        }

        // Add custom token logic if missing
        if (!options.headers['Token'] && !options.headers['token']) {
           let queryToken = targetUrl.searchParams.get('Token') || targetUrl.searchParams.get('token');
           if (queryToken) {
              options.headers['token'] = queryToken;
           }
        }

        const proxyReq = https.request(options, (proxyRes) => {
          // Set CORS headers so browser doesn't block
          res.setHeader('Access-Control-Allow-Origin', '*')
          res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
          res.setHeader('Access-Control-Allow-Headers', 'Authorization, Token, Content-Type')
          res.statusCode = proxyRes.statusCode
          // Forward content-type from upstream
          if (proxyRes.headers['content-type']) {
            res.setHeader('Content-Type', proxyRes.headers['content-type'])
          }
          proxyRes.pipe(res)
        })

        proxyReq.on('error', (err) => {
          console.error('[bh-engine proxy] error:', err.message)
          res.statusCode = 502
          res.end('Proxy error: ' + err.message)
        })

        // The browser typically calls this resource by GET without a body.
        // Forward it upstream as an empty POST to avoid 405 dead-ends.
        if (req.method === 'GET' || req.method === 'HEAD') {
          proxyReq.end()
          return
        }

        req.pipe(proxyReq)
      })
    }
  }
}

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react(), blackholeEngineProxyPlugin()],
  server: {
    port: 5173,
    fs: {
      allow: ['..']
    },
    proxy: {
      '/bh-proxy/blackHole3D': {
        target: 'https://engine3.bjblackhole.com',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/bh-proxy\/blackHole3D/, '/blackHole3D')
      },
      '/bh-proxy/engineweb': {
        target: 'https://engine3.bjblackhole.com',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/bh-proxy\/engineweb/, '/engineweb')
      }
    }
  }
})
