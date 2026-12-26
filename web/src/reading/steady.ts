/** A camera sees tiny changes in every frame: this keeps the answer still until a change lasts. */

import { decide, FACES, type FaceKind, type Reading } from './reader'

const SMOOTHING_MS = 250
const HOLD_MS = 300

export class Steady {
  private shares: Reading['shares'] | null = null
  private last = 0
  private shown: FaceKind | null = null
  private changingSince: number | null = null
  private because: Reading['because'] = []

  constructor(private readonly sureFrom: number) {}

  add(reading: Reading, now: number): Reading {
    const weight = this.shares ? 1 - Math.exp(-(now - this.last) / SMOOTHING_MS) : 1
    const before = this.shares ?? reading.shares
    const shares = Object.fromEntries(
      FACES.map((face) => [face, before[face] + (reading.shares[face] - before[face]) * weight]),
    ) as Reading['shares']
    this.shares = shares
    this.last = now
    const { kind } = decide(shares, this.sureFrom)
    if (this.shown === null) this.shown = kind
    if (kind === this.shown) this.changingSince = null
    else {
      this.changingSince ??= now
      if (now - this.changingSince >= HOLD_MS) {
        this.shown = kind
        this.changingSince = null
      }
    }
    // A frame that says another face brings the reasons of that other face.
    if (reading.kind === this.shown) this.because = reading.because
    return { kind: this.shown, sure: shares[this.shown] >= this.sureFrom, shares, because: this.because }
  }

  forget(): void {
    this.shares = null
    this.shown = null
    this.changingSince = null
    this.because = []
  }
}
