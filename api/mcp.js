const { readFileSync } = require('node:fs')
const { serverInfo, protocolVersion, capabilities, resources } = require('../.well-known/mcp/server-card.json')
const text = readFileSync('llms.txt', 'utf8')

// Stateless Streamable HTTP. Only the fixed, public guide is available.
module.exports = (req, res) => {
  if (req.method !== 'POST') {
    res.setHeader('Allow', 'POST')
    return res.status(405).end()
  }
  if (req.headers.origin && req.headers.origin !== 'https://www.airasilicon.in') {
    return res.status(403).end()
  }
  const { jsonrpc, id, method, params } = req.body || {}
  const reply = result => res.json({ jsonrpc: '2.0', id, result })
  const error = (code, message) => res.json({ jsonrpc: '2.0', id: id ?? null, error: { code, message } })
  if (jsonrpc !== '2.0' || typeof method !== 'string') return error(-32600, 'Invalid request')
  if (id === undefined) return res.status(202).end()
  switch (method) {
    case 'initialize': return reply({ protocolVersion, serverInfo, capabilities })
    case 'ping': return reply({})
    case 'resources/list': return reply({ resources })
    case 'resources/templates/list': return reply({ resourceTemplates: [] })
    case 'resources/read': {
      const { uri, mimeType } = resources[0]
      if (params?.uri !== uri) return error(-32002, 'Resource not found')
      return reply({ contents: [{ uri, mimeType, text }] })
    }
    default: return error(-32601, 'Method not found')
  }
}
