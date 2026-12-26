import { expect, test } from 'vitest'
import { Session } from './session'

test('it adds up how long each face lasted', () => {
  const session = new Session()
  for (const [seen, now] of [['happy', 0], ['happy', 500], ['nobody', 900], ['sad', 1000], ['sad', 1400]] as const) {
    session.add(seen, now)
  }
  expect(session.stretches).toEqual([
    { seen: 'happy', ms: 500 },
    { seen: 'nobody', ms: 400 },
    { seen: 'sad', ms: 500 },
  ])
  expect(session.shares()).toEqual([
    { seen: 'happy', share: 0.5 },
    { seen: 'sad', share: 0.5 },
  ])
})

test('the time with the page asleep does not count', () => {
  const session = new Session()
  session.add('happy', 0)
  session.add('happy', 600_000)
  expect(session.stretches).toEqual([{ seen: 'happy', ms: 1000 }])
})

test('it can show only the last part', () => {
  const session = new Session()
  session.add('happy', 0)
  session.add('happy', 800)
  session.add('sad', 1000)
  session.add('sad', 1600)
  expect(session.lately(1000)).toEqual([
    { seen: 'happy', ms: 200 },
    { seen: 'sad', ms: 800 },
  ])
})

test('without anybody there is nothing to share out', () => {
  const session = new Session()
  session.add('nobody', 0)
  session.add('nobody', 500)
  expect(session.shares()).toEqual([])
})
