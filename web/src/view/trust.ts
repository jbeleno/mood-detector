import { FACES, type FaceKind } from '../reading/reader'
import { element } from './elements'
import { NAMES, percent } from './words'

export interface Measures {
  photos: number
  sure: { share: number; right: number }
  unclear: { unsure: number }
  faces: Record<FaceKind, { photos: number; right: number; unsure: number; wrong: number }>
}

const OUTCOMES = [
  ['right', 'la reconoce'],
  ['unsure', 'duda'],
  ['wrong', 'se equivoca'],
] as const

/** Shares out ten dots so that they always add up to ten. The largest remainders round up; in a tie, the worst news. */
export function outOfTen(shares: number[]): number[] {
  const tens = shares.map((share) => Math.floor(share * 10 + 1e-9))
  const rests = shares.map((share, i) => ({ i, rest: Math.round((share * 10 - (tens[i] ?? 0)) * 1e6) }))
  const order = rests.sort((a, b) => b.rest - a.rest || b.i - a.i)
  const missing = 10 - tens.reduce((sum, ten) => sum + ten, 0)
  for (const { i } of order.slice(0, missing)) tens[i] = (tens[i] ?? 0) + 1
  return tens
}

function row(face: FaceKind, measures: Measures['faces'][FaceKind]): HTMLLIElement {
  const tens = outOfTen(OUTCOMES.map(([outcome]) => measures[outcome]))
  const item = document.createElement('li')
  const name = document.createElement('strong')
  name.textContent = NAMES[face]
  const dots = document.createElement('span')
  dots.className = 'dots'
  dots.setAttribute('aria-hidden', 'true')
  for (const [i, [outcome]] of OUTCOMES.entries()) {
    for (let n = 0; n < (tens[i] ?? 0); n++) {
      const dot = document.createElement('i')
      dot.className = outcome
      dots.append(dot)
    }
  }
  const text = document.createElement('span')
  const [right, ...rest] = OUTCOMES.map(([, words], i) => ({ words, ten: tens[i] ?? 0 }))
  const others = rest.filter(({ ten }) => ten > 0).map(({ words, ten }) => `en ${String(ten)} ${words}`)
  text.textContent = `De cada 10, reconoce ${String(right?.ten ?? 0)}${others.length ? `; ${others.join(' y ')}` : ''}.`
  item.append(name, dots, text)
  return item
}

export function showTrust({ photos, sure, unclear, faces }: Measures): void {
  element('found', HTMLOListElement).replaceChildren(...FACES.map((face) => row(face, faces[face])))
  element('trust-note', HTMLParagraphElement).textContent =
    `Medido con ${String(photos)} fotos de autores que no había visto. Afirma algo en el ${percent(sure.share)} de ellas, ` +
    `y ahí acierta el ${percent(sure.right)}. En las demás dice «quizá». ` +
    `Con caras que no son ninguna de estas cuatro solo duda en el ${percent(unclear.unsure)}: en el resto afirma algo que no es.`
}
