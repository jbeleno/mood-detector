import { screen } from '@testing-library/dom'
import { expect, test } from 'vitest'
import measures from '../reading/measures.json'
import { outOfTen, showTrust } from './trust'
import { percent } from './words'

test('the ten dots always add up to ten', () => {
  expect(outOfTen([0.55, 0.25, 0.2])).toEqual([5, 3, 2])
  expect(outOfTen([0.34, 0.42, 0.24])).toEqual([3, 4, 3])
  expect(outOfTen([1, 0, 0])).toEqual([10, 0, 0])
  expect(outOfTen([1 / 3, 1 / 3, 1 / 3]).reduce((sum, ten) => sum + ten)).toBe(10)
})

test('it says how often it recognises each face, and how often it does not', () => {
  showTrust(measures)
  const rows = document.querySelectorAll('#found li')
  expect(rows).toHaveLength(4)
  for (const item of rows) expect(item.querySelectorAll('.dots i')).toHaveLength(10)
  const note = screen.getByText(new RegExp(`Medido con ${String(measures.photos)} fotos`))
  expect(note.textContent).toContain(`solo duda en el ${percent(measures.unclear.unsure)}`)
})
