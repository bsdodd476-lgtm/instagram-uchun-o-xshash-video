// Usage: [SCENE=qism2/scene.html] node render.js stills 0.5,3.0,6 outdir   |   node render.js video out.mp4 [start] [end]
const http = require('http');
const fs = require('fs');
const path = require('path');
const { spawn } = require('child_process');
const { chromium } = require('playwright');

const ROOT = __dirname;
const types = { '.html': 'text/html', '.js': 'text/javascript', '.woff2': 'font/woff2' };
const server = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(ROOT) || !fs.existsSync(p)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': types[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});

(async () => {
  await new Promise(r => server.listen(0, r));
  const port = server.address().port;
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('console', m => console.log('[page]', m.text()));
  page.on('pageerror', e => console.log('[pageerror]', e.message));
  await page.goto(`http://127.0.0.1:${port}/${process.env.SCENE || 'scene.html'}`);
  await page.waitForFunction(() => window.sceneReady === true && typeof window.renderFrame === 'function', null, { timeout: 120000 });

  const mode = process.argv[2];
  if (mode === 'stills') {
    const times = process.argv[3].split(',').map(Number);
    const dir = process.argv[4]; fs.mkdirSync(dir, { recursive: true });
    for (const t of times) {
      const t0 = Date.now();
      const url = await page.evaluate(t => window.renderFrame(t), t);
      fs.writeFileSync(path.join(dir, `t_${t.toFixed(2)}.jpg`), Buffer.from(url.split(',')[1], 'base64'));
      console.log('frame', t, Date.now() - t0, 'ms');
    }
  } else {
    const outFile = process.argv[3];
    const start = Number(process.argv[4] || 0), end = Number(process.argv[5] || 39.0);
    const FPS = 30; const n = Math.round((end - start) * FPS);
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-level:v', '4.1', '-crf', '14', '-maxrate', '16M', '-bufsize', '24M', '-g', String(FPS), '-keyint_min', String(FPS), '-sc_threshold', '0', '-pix_fmt', 'yuv420p', '-r', String(FPS), outFile], { stdio: ['pipe', 'inherit', 'inherit'] });
    const t0 = Date.now();
    for (let i = 0; i < n; i++) {
      const t = start + i / FPS;
      const url = await page.evaluate(t => window.renderFrame(t), t);
      const buf = Buffer.from(url.split(',')[1], 'base64');
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (i % 60 === 0) console.log(`frame ${i}/${n} t=${t.toFixed(2)} elapsed ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
    console.log('done', outFile, ((Date.now() - t0) / 1000).toFixed(0), 's');
  }
  await browser.close(); server.close();
})().catch(e => { console.error(e); process.exit(1); });
