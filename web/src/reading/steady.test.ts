import { expect, test } from 'vitest'
import { FACES, type FaceKind, type Reading } from './reader'
import { Steady } from './steady'

const FRAME_MS = 33

function reading(kind: FaceKind, confidence = 0.97): Reading {
  const rest = (1 - confidence) / 3
  const shares = Object.fromEntries(FACES.map((face) => [face, face === kind ? confidence : rest])) as Reading['shares']
  return { kind, sure: true, shares, because: [] }
}

function play(steady: Steady, frames: Reading[], start = 0): Reading[] {
  return frames.map((frame, i) => steady.add(frame, start + i * FRAME_MS))
}

test('one odd frame does not change the answer', () => {
  const steady = new Steady(0.6)
  play(steady, Array<Reading>(10).fill(reading('happy')))
  expect(steady.add(reading('angry'), 10 * FRAME_MS).kind).toBe('happy')
})

test('one odd frame does not lend its reasons to the face that is shown', () => {
  const steady = new Steady(0.6)
  const smile = { gesture: 'mouthSmile', more: true }
  steady.add({ ...reading('happy'), because: [smile] }, 0)
  const odd = steady.add({ ...reading('angry'), because: [{ gesture: 'browDown', more: true }] }, FRAME_MS)
  expect(odd).toMatchObject({ kind: 'happy', because: [smile] })
})

test('a face that lasts changes the answer in less than a second', () => {
  const steady = new Steady(0.6)
  play(steady, Array<Reading>(10).fill(reading('happy')))
  const after = play(steady, Array<Reading>(30).fill(reading('sad')), 330)
  expect(after[0]?.kind).toBe('happy')
  expect(after.at(-1)?.kind).toBe('sad')
})

test('going back and forth keeps one answer', () => {
  const steady = new Steady(0.6)
  const frames = Array.from({ length: 60 }, (_, i) => reading(i % 2 ? 'angry' : 'neutral', 0.55))
  expect(new Set(play(steady, frames).map(({ kind }) => kind)).size).toBe(1)
})

test('a confidence that trembles around the limit does not flicker', () => {
  const steady = new Steady(0.6)
  const frames = Array.from({ length: 60 }, (_, i) => reading('happy', i % 2 ? 0.45 : 0.9))
  expect(new Set(play(steady, frames).map(({ sure }) => sure))).toEqual(new Set([true]))
})

test('it changes at the same pace with a slow camera', () => {
  const change = (frameMs: number) => {
    const steady = new Steady(0.6)
    steady.add(reading('happy'), 0)
    for (let now = frameMs; now < 5000; now += frameMs) if (steady.add(reading('sad'), now).kind === 'sad') return now
    return Infinity
  }
  expect(Math.abs(change(33) - change(100))).toBeLessThanOrEqual(150)
})

test('a new person starts from nothing', () => {
  const steady = new Steady(0.6)
  play(steady, Array<Reading>(10).fill(reading('happy')))
  steady.forget()
  expect(steady.add(reading('angry'), 400).kind).toBe('angry')
})
