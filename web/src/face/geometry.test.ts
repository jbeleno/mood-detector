import { expect, test } from 'vitest'
import { closeUp, fill, placed, straightened, type Point } from './geometry'

/** An upright oval face, turned by that angle around its centre. */
function face(centre: Point, height: number, angle = 0): Point[] {
  const points = Array.from({ length: 478 }, (_, i) => {
    const around = (i / 478) * Math.PI * 2
    return { x: Math.cos(around) * height * 0.35, y: (Math.sin(around) * height) / 2 }
  })
  points[33] = { x: -height * 0.2, y: -height * 0.1 }
  points[263] = { x: height * 0.2, y: -height * 0.1 }
  return points.map(({ x, y }) => ({
    x: centre.x + x * Math.cos(angle) - y * Math.sin(angle),
    y: centre.y + x * Math.sin(angle) + y * Math.cos(angle),
  }))
}
const SQUARE = { width: 1000, height: 1000 }

test('a wide picture loses its sides in a tall pane', () => {
  expect(fill({ width: 1600, height: 900 }, { width: 300, height: 300 })).toEqual({ x: 350, y: 0, width: 900, height: 900 })
})

test('it gets close to a small face without leaving the picture', () => {
  const crop = closeUp(SQUARE, { width: 400, height: 400 }, face({ x: 0.05, y: 0.06 }, 0.12))
  expect(crop.width).toBeLessThan(300)
  expect(crop.x).toBe(0)
  expect(crop.y).toBe(0)
})

test('it never asks for more than the picture has', () => {
  const crop = closeUp(SQUARE, { width: 400, height: 400 }, face({ x: 0.5, y: 0.5 }, 0.95))
  expect(crop).toEqual({ x: 0, y: 0, width: 1000, height: 1000 })
})

test('a point of the picture lands on the same place of the crop', () => {
  const crop = { x: 200, y: 100, width: 400, height: 400 }
  expect(placed(crop, SQUARE, { width: 200, height: 200 })({ x: 0.4, y: 0.3 })).toEqual({ x: 100, y: 100 })
})

test('the face on its own is always upright and in the middle', () => {
  const pane = { width: 500, height: 500 }
  const tilted = face({ x: 0.3, y: 0.7 }, 0.2, 0.4)
  const place = straightened(tilted, SQUARE, pane)
  const [left, right] = [place(tilted[33] as Point), place(tilted[263] as Point)]
  expect(left.y).toBeCloseTo(right.y)
  expect(Math.abs((left.x + right.x) / 2 - 250)).toBeLessThan(2)
})
