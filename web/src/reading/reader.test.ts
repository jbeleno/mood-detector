import { expect, test } from 'vitest'
import cases from './cases.json'
import { FACES, read, type Gestures, type Weights } from './reader'
import weights from './reader.json'

const MODEL: Weights = {
  gestures: ['mouthSmile', 'browDown'],
  middle: [0.2, 0.1],
  spread: [0.2, 0.1],
  weights: { happy: [3, 0], sad: [-1, 0], angry: [-1, 3], neutral: [-1, -1], unclear: [1, 1] },
  start: { happy: 0, sad: 0, angry: 0, neutral: 0.5, unclear: 0 },
  sureFrom: 0.7,
}

test('a clear gesture gives its face, and says why', () => {
  const reading = read({ mouthSmileLeft: 0.9, mouthSmileRight: 0.7 }, MODEL)
  expect(reading.kind).toBe('happy')
  expect(reading.sure).toBe(true)
  expect(reading.because).toEqual([{ gesture: 'mouthSmile', more: true }])
})

test('what the four faces leave up to one is doubt', () => {
  const sum = (gestures: Gestures) => Object.values(read(gestures, MODEL).shares).reduce((all, share) => all + share)
  const clear = sum({ mouthSmileLeft: 0.9, mouthSmileRight: 0.9 })
  const confusing = sum({ mouthSmileLeft: 0.4, mouthSmileRight: 0.4, browDownLeft: 0.15, browDownRight: 0.15 })
  expect(clear).toBeLessThan(1)
  expect(confusing).toBeLessThan(clear)
})

test('both sides of the face count the same', () => {
  const left = read({ browDownLeft: 0.4, browDownRight: 0 }, MODEL)
  const right = read({ browDownLeft: 0, browDownRight: 0.4 }, MODEL)
  expect(left.shares).toEqual(right.shares)
})

test('between two faces it is not sure', () => {
  const reading = read({ mouthSmileLeft: 0.2, mouthSmileRight: 0.2, browDownLeft: 0.1, browDownRight: 0.1 }, MODEL)
  expect(reading.sure).toBe(false)
})

test.each(cases.map((one, i) => [i, one] as const))('the page answers like the reader that was measured (case %i)', (_, one) => {
  const { shares } = read(one.gestures, weights)
  for (const face of FACES) expect(shares[face]).toBeCloseTo(one.shares[face], 3)
})
