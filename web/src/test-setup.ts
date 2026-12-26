import '@testing-library/jest-dom/vitest'
import { readFileSync } from 'node:fs'
import { beforeEach } from 'vitest'

const page = new DOMParser().parseFromString(readFileSync('index.html', 'utf8'), 'text/html')

// jsdom neither draws nor opens pictures.
HTMLCanvasElement.prototype.getContext = () => null
HTMLImageElement.prototype.decode = function () {
  return this.src.includes('broken') ? Promise.reject(new Error('broken')) : Promise.resolve()
}

beforeEach(() => {
  document.body.innerHTML = page.body.innerHTML
  document.body.dataset.seen = 'neutral'
  URL.createObjectURL = (file) => `blob:${(file as File).name}`
  URL.revokeObjectURL = () => undefined
})
