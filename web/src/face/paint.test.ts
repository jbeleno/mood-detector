import { expect, test } from 'vitest'
import { mask, trace } from './paint'

/** Notes what is asked of the pen, because jsdom does not draw. */
function notebook() {
  const asked: string[] = []
  const pen = new Proxy({} as Record<string, unknown>, {
    get: (kept, name: string) => kept[name] ?? ((...values: unknown[]) => asked.push(`${name}(${values.join(',')})`)),
    set: (kept, name: string, value) => {
      kept[name] = value
      asked.push(`${name}=${String(value)}`)
      return true
    },
  })
  return { asked, pen: pen as unknown as CanvasRenderingContext2D }
}
const points = Array.from({ length: 478 }, (_, i) => ({ x: i, y: i }))
const same = (point: { x: number; y: number }) => point

test('the face on its own uses the colours of its answer', () => {
  const { asked, pen } = notebook()
  mask(pen, points, same, { skin: 'pink', ink: 'black', inside: 'white' }, 4)
  for (const colour of ['pink', 'black', 'white']) expect(asked).toContain(`fillStyle=${colour}`)
  expect(asked.filter((line) => line.startsWith('fill('))).toHaveLength(9)
})

test('over the photo it only draws lines', () => {
  const { asked, pen } = notebook()
  trace(pen, points, same, 2)
  expect(asked.some((line) => line.startsWith('fill('))).toBe(false)
  expect(asked.filter((line) => line.startsWith('stroke('))).toHaveLength(12)
})

test('a face with missing points does not break the drawing', () => {
  const { pen } = notebook()
  expect(() => {
    mask(pen, points.slice(0, 5), same, { skin: 'a', ink: 'b', inside: 'c' }, 4)
  }).not.toThrow()
})
