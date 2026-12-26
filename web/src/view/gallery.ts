/** The ready-made photos: their buttons, which one is on, and whose it is. */

import { EXAMPLES, type Example } from '../sources/examples'
import { element } from './elements'

export function listExamples(choose: (example: Example) => void): void {
  element('examples', HTMLUListElement).replaceChildren(
    ...EXAMPLES.map((example) => {
      const item = document.createElement('li')
      const button = document.createElement('button')
      const picture = document.createElement('img')
      button.type = 'button'
      button.dataset.file = example.file
      picture.src = example.file
      picture.alt = example.about
      button.append(picture)
      button.addEventListener('click', () => {
        choose(example)
      })
      item.append(button)
      return item
    }),
  )
}

/** Marks the example that is on, with its credit. Without one, none is marked. */
export function showCredit(example?: Example): void {
  for (const button of document.querySelectorAll<HTMLButtonElement>('#examples button')) {
    button.setAttribute('aria-pressed', String(button.dataset.file === example?.file))
  }
  const credit = element('credit', HTMLElement)
  credit.replaceChildren()
  if (!example) return
  const link = document.createElement('a')
  link.href = example.page
  link.textContent = `Foto: ${example.author}, ${example.licence}, recortada`
  if (example.note) credit.append(`${example.note} `)
  credit.append(link)
}
