import { createServer } from 'node:http'
import { readFile } from 'node:fs/promises'
import { extname } from 'node:path'
import { spawn } from 'node:child_process'
import { pathToFileURL } from 'node:url'
export async function preview(folder = 'dist') {
  const server = createServer(async (req, res) => {
    const file = req.url === '/' ? 'index.html' : req.url.slice(1)
    const mime = {
      '.html': 'text/html; charset=utf-8',
      '.css': 'text/css',
      '.js': 'text/javascript',
      '.png': 'image/png',
    }[extname(file)]
    if (
      !['GET', 'HEAD'].includes(req.method) ||
      req.headers.host !== '127.0.0.1:' + server.address().port ||
      !mime ||
      !/^(assets\/)?[\w.-]+$/.test(file)
    ) {
      res.writeHead(404).end()
      return
    }
    try {
      const data = await readFile(new URL('./' + folder + '/' + file, import.meta.url))
      res
        .writeHead(200, {
          'content-type': mime,
          'Cache-Control': 'no-store',
          'X-Frame-Options': 'DENY',
          'Referrer-Policy': 'no-referrer',
        })
        .end(data)
    } catch {
      res.writeHead(404).end()
    }
  })
  await new Promise((resolve, reject) => server.once('error', reject).listen(0, '127.0.0.1', resolve))
  return { server, url: 'http://127.0.0.1:' + server.address().port + '/' }
}
if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  const { url } = await preview(process.argv.includes('--f1') ? 'f1' : 'dist')
  console.log('维多利加 · 演示数据 · 未连接真实服务\n' + url + '\n关闭此窗口或按 Ctrl+C 结束本次预览。')
  if (!process.argv.includes('--quiet'))
    spawn('rundll32.exe', ['url.dll,FileProtocolHandler', url], { windowsHide: true })
}
