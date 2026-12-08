// 运行子命令并把 stdout/stderr 同时输出到控制台与 frontend/log/ 下的日志文件
import { spawn } from 'node:child_process'
import { createWriteStream, mkdirSync } from 'node:fs'
import { resolve } from 'node:path'

const logDir = resolve(process.cwd(), 'log')
mkdirSync(logDir, { recursive: true })
const logFile = resolve(logDir, process.env.LOG_NAME || 'frontend.log')
const stream = createWriteStream(logFile, { flags: 'a' })

const [command, ...args] = process.argv.slice(2)
const child = spawn(command, args, {
  shell: process.platform === 'win32',
  stdio: ['inherit', 'pipe', 'pipe'],
})

const tee = (chunk, target) => {
  target.write(chunk)
  stream.write(chunk)
}
child.stdout.on('data', (chunk) => tee(chunk, process.stdout))
child.stderr.on('data', (chunk) => tee(chunk, process.stderr))
child.on('exit', (code) => {
  stream.end()
  process.exit(code ?? 0)
})
