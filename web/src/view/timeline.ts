import type { Session } from '../reading/session'
import { element } from './elements'
import { NAMES, percent } from './words'

const SHOWN_MS = 60_000

export function showSession(session: Session): void {
  const strip = element('minute', HTMLDivElement)
  const lately = session.lately(SHOWN_MS)
  strip.replaceChildren(
    ...lately.map(({ seen, ms }) => {
      const piece = document.createElement('span')
      piece.dataset.seen = seen
      piece.style.flexBasis = `${String((ms / SHOWN_MS) * 100)}%`
      return piece
    }),
  )
  const parts = session.shares().map(({ seen, share }) => `${NAMES[seen]} ${percent(share)}`)
  strip.setAttribute('aria-label', `Último minuto. ${parts.join(', ')}`)
  element('summary', HTMLParagraphElement).textContent = parts.join(' · ')
}
