/** How long each face has lasted since the camera was opened. */

import type { FaceKind } from './reader'

export type Seen = FaceKind | 'unsure' | 'nobody'
export interface Stretch {
  seen: Seen
  ms: number
}

const LONGEST_GAP_MS = 1000

export class Session {
  readonly stretches: Stretch[] = []
  private last: number | null = null

  add(seen: Seen, now: number): void {
    const ms = this.last === null ? 0 : Math.min(now - this.last, LONGEST_GAP_MS)
    this.last = now
    const current = this.stretches.at(-1)
    if (current?.seen === seen) current.ms += ms
    else this.stretches.push({ seen, ms })
  }

  /** The most recent stretches, up to that much time. */
  lately(ms: number): Stretch[] {
    const found: Stretch[] = []
    let left = ms
    for (const stretch of this.stretches.toReversed()) {
      if (left <= 0) break
      found.unshift({ ...stretch, ms: Math.min(stretch.ms, left) })
      left -= stretch.ms
    }
    return found
  }

  shares(): { seen: Seen; share: number }[] {
    const withFace = this.stretches.filter(({ seen }) => seen !== 'nobody')
    const total = withFace.reduce((sum, { ms }) => sum + ms, 0)
    if (total === 0) return []
    const by = new Map<Seen, number>()
    for (const { seen, ms } of withFace) by.set(seen, (by.get(seen) ?? 0) + ms)
    return [...by].map(([seen, ms]) => ({ seen, share: ms / total })).sort((a, b) => b.share - a.share)
  }
}
