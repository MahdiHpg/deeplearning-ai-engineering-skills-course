// @ts-check
const { spawn } = require('child_process');
const http = require('http');
const fs = require('fs');
const path = require('path');

function findBrowser() {
  if (process.env.BROWSER_PATH && fs.existsSync(process.env.BROWSER_PATH)) {
    return process.env.BROWSER_PATH;
  }
  const candidates = [
    'C:\\Program Files\\BraveSoftware\\Brave-Browser\\Application\\brave.exe',
    'C:\\Program Files (x86)\\BraveSoftware\\Brave-Browser\\Application\\brave.exe',
    path.join(process.env.LOCALAPPDATA || '', 'BraveSoftware\\Brave-Browser\\Application\\brave.exe'),
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
    path.join(process.env.LOCALAPPDATA || '', 'Google\\Chrome\\Application\\chrome.exe'),
    'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
    'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe'
  ];
  for (const c of candidates) {
    if (c && fs.existsSync(c)) return c;
  }
  return 'C:\\Program Files\\BraveSoftware\\Brave-Browser\\Application\\brave.exe';
}

const BRAVE_PATH = findBrowser();
const BASE_DIR = path.resolve(__dirname, '..');
const HTML_FILE = path.join(BASE_DIR, 'book.html');
const PDF_OUTPUT = path.join(BASE_DIR, 'AI-Engineering-Skills-Map-FA.pdf');
const PORT = 9226;

async function sleep(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}

async function getBrowserVersion(port) {
  for (let i = 0; i < 40; i++) {
    await sleep(250);
    try {
      const data = await new Promise((resolve, reject) => {
        const req = http.get(`http://127.0.0.1:${port}/json/version`, res => {
          let buf = '';
          res.on('data', chunk => buf += chunk);
          res.on('end', () => {
            try {
              resolve(JSON.parse(buf));
            } catch (e) {
              reject(e);
            }
          });
        });
        req.on('error', reject);
        req.setTimeout(1000, () => req.destroy());
      });
      return data;
    } catch (e) {}
  }
  throw new Error('Browser CDP connection error.');
}

async function main() {
  console.log('Dar hal ejraye browser headless...');
  const tempDir = path.join(process.env.TEMP || 'C:\\Temp', `skills_pdf_gen_${Date.now()}`);
  fs.mkdirSync(tempDir, { recursive: true });

  // Copy HTML to ASCII temp path to prevent file:// encoding errors on Windows
  const tempHtml = path.join(tempDir, 'book.html');
  fs.copyFileSync(HTML_FILE, tempHtml);

  const browserProc = spawn(BRAVE_PATH, [
    '--headless=new',
    `--remote-debugging-port=${PORT}`,
    `--user-data-dir=${tempDir}\\profile`,
    '--no-first-run',
    '--no-default-browser-check',
    '--disable-gpu',
    '--disable-extensions',
    '--disable-background-networking',
    '--run-all-compositor-stages-before-draw',
    'about:blank'
  ]);

  browserProc.on('error', err => {
    console.error('Khata dar ejraye browser:', err);
  });

  try {
    const versionInfo = await getBrowserVersion(PORT);
    console.log(`Motesel shod be: ${versionInfo.Browser}`);

    const ws = new WebSocket(versionInfo.webSocketDebuggerUrl);
    let msgId = 1;
    const pending = new Map();

    ws.onmessage = (event) => {
      const msg = JSON.parse(event.data);
      if (pending.has(msg.id)) {
        const { resolve, reject } = pending.get(msg.id);
        pending.delete(msg.id);
        if (msg.error) reject(new Error(msg.error.message));
        else resolve(msg.result);
      }
    };

    await new Promise((resolve, reject) => {
      ws.onopen = resolve;
      ws.onerror = reject;
    });

    function send(method, params = {}) {
      return new Promise((resolve, reject) => {
        const id = msgId++;
        pending.set(id, { resolve, reject });
        ws.send(JSON.stringify({ id, method, params }));
      });
    }

    const target = await send('Target.createTarget', { url: 'about:blank' });
    const session = await send('Target.attachToTarget', { targetId: target.targetId, flatten: true });
    const sessionId = session.sessionId;

    function sendSession(method, params = {}) {
      return new Promise((resolve, reject) => {
        const id = msgId++;
        pending.set(id, { resolve, reject });
        ws.send(JSON.stringify({ id, sessionId, method, params }));
      });
    }

    await sendSession('Page.enable');
    await sendSession('Runtime.enable');

    const fileUrl = 'file:///' + tempHtml.replace(/\\/g, '/');
    console.log(`Bar-gozari file: ${fileUrl}`);
    await sendSession('Page.navigate', { url: fileUrl });

    for (let i = 0; i < 30; i++) {
      await sleep(500);
      try {
        const res = await sendSession('Runtime.evaluate', {
          expression: 'document.readyState === "complete" && document.fonts.status === "loaded"',
          returnByValue: true
        });
        if (res.result && res.result.value) {
          console.log('Safe va font-ha kamel load shodand!');
          break;
        }
      } catch (e) {}
    }

    await sleep(1500);

    const headerHtml = `
      <div style="font-family: -apple-system, sans-serif; font-size: 8px; width: 100%; display: flex; justify-content: space-between; padding: 0 16mm; color: #94a3b8; direction: rtl;">
        <span>نقشه جامع مهارت‌های مهندسی هوش مصنوعی — DeepLearning.AI</span>
        <span>راهنمای آموزشی فارسی</span>
      </div>
    `;

    const footerHtml = `
      <div style="font-family: -apple-system, sans-serif; font-size: 8px; width: 100%; display: flex; justify-content: space-between; padding: 0 16mm; color: #64748b; direction: rtl;">
        <span style="color: #e11d48; font-weight: 600;">AI Engineering Skills Map</span>
        <span>صفحه <span class="pageNumber"></span> از <span class="totalPages"></span></span>
      </div>
    `;

    console.log('Dar hal tolid PDF ba CDP...');
    const printResult = await sendSession('Page.printToPDF', {
      printBackground: true,
      preferCSSPageSize: true,
      paperWidth: 8.27,
      paperHeight: 11.69,
      marginTop: 0.62,
      marginBottom: 0.62,
      marginLeft: 0.5,
      marginRight: 0.5,
      displayHeaderFooter: true,
      headerTemplate: headerHtml,
      footerTemplate: footerHtml,
      generateTaggedPDF: true
    });

    const pdfBuffer = Buffer.from(printResult.data, 'base64');
    const possibleTargets = [
      PDF_OUTPUT,
      path.join(BASE_DIR, 'AI-Engineering-Skills-Map-FA-Updated.pdf')
    ];

    let finalOutputPath = null;
    for (const targetPath of possibleTargets) {
      try {
        fs.writeFileSync(targetPath, pdfBuffer);
        finalOutputPath = targetPath;
        console.log(`PDF zakhire shod dar: ${targetPath}`);
        break;
      } catch (e) {
        if (e.code === 'EBUSY') {
          console.log(`File ghofl ast (${path.basename(targetPath)}), talash ba nam jaygozin...`);
        } else {
          throw e;
        }
      }
    }

    if (!finalOutputPath) {
      finalOutputPath = path.join(BASE_DIR, `AI-Engineering-Skills-Map-FA-${Date.now()}.pdf`);
      fs.writeFileSync(finalOutputPath, pdfBuffer);
    }

    fs.writeFileSync(path.join(BASE_DIR, '.active_pdf.txt'), finalOutputPath, 'utf-8');
    const sizeMb = (pdfBuffer.length / (1024 * 1024)).toFixed(2);
    console.log(`Payan! Hajm file: ${sizeMb} MB`);

    ws.close();
  } finally {
    browserProc.kill();
    try {
      fs.rmSync(tempDir, { recursive: true, force: true });
    } catch (e) {}
  }
}

main().catch(err => {
  console.error('Khata dar tolid PDF:', err);
  process.exit(1);
});
