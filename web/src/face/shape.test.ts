import { expect, test } from 'vitest'
import { shapeOf, type Point3 } from './shape'
import face from './shape.test.json'

const points = face.points.map(([x = 0, y = 0, z = 0]) => ({ x, y, z }))
const size = { width: face.width, height: face.height }
const complete = (places: Point3[]) => {
  const all = Array.from({ length: 478 }, () => ({ x: 0, y: 0, z: 0 }))
  face.places.forEach((place, i) => (all[place] = places[i] ?? { x: 0, y: 0, z: 0 }))
  return all
}

test('the page measures a face like the Python that learned from them', () => {
  const measured = shapeOf(complete(points), size)
  expect(Object.keys(measured)).toEqual(Object.keys(face.shape))
  for (const [name, value] of Object.entries(face.shape)) expect(measured[name], name).toBeCloseTo(value, 5)
})

test('a tilted head, further away, measures the same', () => {
  const turn = 0.4
  const moved = points.map(({ x, y, z }) => {
    const [px, py] = [x * size.width, y * size.height]
    return {
      x: ((px * Math.cos(turn) - py * Math.sin(turn)) * 0.5 + 40) / size.width,
      y: ((px * Math.sin(turn) + py * Math.cos(turn)) * 0.5 + 90) / size.height,
      z: z * 0.5,
    }
  })
  const [before, after] = [shapeOf(complete(points), size), shapeOf(complete(moved), size)]
  for (const [name, value] of Object.entries(before)) expect(after[name], name).toBeCloseTo(value, 6)
})
