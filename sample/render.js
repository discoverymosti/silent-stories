// Renders sample/gps.html to a silent video: node render.js timeline.json out.mp4 [fps]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');
(async () => {
  const [tlFile, dest, fpsArg] = process.argv.slice(2), fps = Number(fpsArg || 30);
  const tl = JSON.parse(fs.readFileSync(tlFile, 'utf8')), total = tl[tl.length - 1].start + tl[tl.length - 1].dur;
  const browser = await chromium.launch(), page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.goto('file://' + path.join(__dirname, 'gps.html'));
  await page.evaluate(async t => { await document.fonts.load('800 80px Inter'); await document.fonts.load('600 40px Inter'); await document.fonts.load('700 40px Inter'); setTimeline(t); }, tl);
  const ff = spawn('ffmpeg', ['-nostdin', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(fps), '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', String(fps), dest], { stdio: ['pipe', 'inherit', 'inherit'] });
  const frames = Math.ceil(total * fps);
  for (let f = 0; f < frames; f++) {
    const b64 = await page.evaluate(t => { draw(t); return document.getElementById('c').toDataURL('image/jpeg', 0.95).split(',')[1]; }, f / fps);
    if (!ff.stdin.write(Buffer.from(b64, 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await browser.close();
  console.log(`${frames} frames, ${total.toFixed(1)} s -> ${dest}`);
})();
