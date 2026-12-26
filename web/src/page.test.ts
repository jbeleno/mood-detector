import { readFileSync } from 'node:fs'
import { expect, test } from 'vitest'

/** This is what keeps the promise that no picture leaves the device: the browser refuses any other address. */
test('the page can only talk to where it came from', () => {
  const page = new DOMParser().parseFromString(readFileSync('index.html', 'utf8'), 'text/html')
  const policy = page.querySelector<HTMLMetaElement>('meta[http-equiv="Content-Security-Policy"]')?.content ?? ''
  const rules = new Map(
    policy.split(';').map((rule) => {
      const [name = '', ...sources] = rule.trim().split(/\s+/)
      return [name, sources]
    }),
  )
  expect(rules.get('default-src')).toEqual(["'none'"])
  expect(rules.get('connect-src')).toEqual(["'self'"])
  expect(rules.get('form-action')).toEqual(["'none'"])
  const here = ["'self'", "'none'", "'unsafe-inline'", "'wasm-unsafe-eval'", 'blob:', 'data:']
  expect([...rules.values()].flat().filter((source) => !here.includes(source))).toEqual([])
})
