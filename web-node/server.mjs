import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { createServer } from 'node:http'

const proof = createHash('sha256').update(readFileSync('/tmp/cyctf-flag')).digest('hex')
const server = createServer((req, res) => {
  if (req.method !== 'GET' || req.url !== '/') {
    res.writeHead(404).end()
    return
  }
  res.writeHead(200, { 'Content-Type': 'text/plain', 'Cache-Control': 'no-store' })
  res.end(proof + '\n')
})

server.headersTimeout = 5000
server.requestTimeout = 5000
server.maxConnections = 64
server.listen(8080, '0.0.0.0')
