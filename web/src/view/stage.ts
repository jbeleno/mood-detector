/** The picture with its lines, the face on its own, and what it looks like. */

import type { Face } from '../face/finder'
import { closeUp, fill, placed, straightened, type Size } from '../face/geometry'
import { mask, trace, type Colours } from '../face/paint'
import { FACES, type Reading } from '../reading/reader'
import type { Seen } from '../reading/session'
import { element, pen } from './elements'
import { NAMES, SHORT, why } from './words'

const READING_MS = 700

export interface Scene {
  picture: HTMLCanvasElement | HTMLVideoElement
  live: boolean
  face: Face | null
  reading: Reading | null
}

export const seenIn = ({ face, reading }: Pick<Scene, 'face' | 'reading'>): Seen => {
  if (!face || !reading) return 'nobody'
  return reading.sure ? reading.kind : 'unsure'
}

/** What it says in large: a doubt still names the most likely face. */
export function headline({ face, reading }: Pick<Scene, 'face' | 'reading'>): string {
  const seen = seenIn({ face, reading })
  return seen === 'unsure' && reading ? `Quizá ${SHORT[reading.kind]}` : NAMES[seen]
}

export function detail({ face, reading, live }: Pick<Scene, 'face' | 'reading' | 'live'>): string {
  if (!face || !reading) {
    return live
      ? 'Mira de frente, con luz en la cara y sin alejarte mucho.'
      : 'Prueba con una foto de frente donde la cara se vea grande.'
  }
  const others = face.among > 1 ? ` Hay ${String(face.among)} caras: leo la más grande.` : ''
  if (!reading.sure) {
    const [first, second] = FACES.toSorted((a, b) => reading.shares[b] - reading.shares[a])
    return `No lo veo claro: entre ${SHORT[first ?? 'neutral']} y ${SHORT[second ?? 'neutral']}.${others}`
  }
  const reasons = why(reading.because)
  const because = reasons.length ? `Por qué: ${reasons.join(' y ')}.` : 'Ningún gesto destaca.'
  return because + others
}

function sizeOf(picture: Scene['picture']): Size {
  return picture instanceof HTMLVideoElement
    ? { width: picture.videoWidth, height: picture.videoHeight }
    : { width: picture.width, height: picture.height }
}

export class Stage {
  private readonly picture = element('picture', HTMLCanvasElement)
  private readonly mask = element('mask', HTMLCanvasElement)
  private readonly name = element('name', HTMLParagraphElement)
  private readonly detail = element('detail', HTMLParagraphElement)
  private scene: Scene | null = null
  private explained = 0
  lines = true

  show(scene: Scene): void {
    this.scene = scene
    document.body.dataset.seen = seenIn(scene)
    const title = headline(scene)
    const changed = this.name.textContent !== title
    if (changed) this.name.textContent = title
    const now = performance.now()
    // With the camera the reasons change in every frame, too fast to read them.
    if (changed || !scene.live || now - this.explained >= READING_MS) {
      this.detail.textContent = detail(scene)
      this.explained = now
    }
    this.draw()
  }

  /** While the reader opens, the photo is already there. */
  wait(picture: Scene['picture'] | null, message: string): void {
    this.scene = picture ? { picture, live: false, face: null, reading: null } : null
    document.body.dataset.seen = 'waiting'
    this.name.textContent = message
    this.detail.textContent = ''
    this.draw()
  }

  draw(): void {
    this.drawPicture()
    this.drawMask()
  }

  private drawPicture(): void {
    const brush = pen(this.picture)
    if (!brush || !this.scene) return
    const { picture, face, live } = this.scene
    const size = sizeOf(picture)
    if (!size.width || !size.height) return
    const pane = { width: this.picture.clientWidth, height: this.picture.clientHeight }
    const crop = face && !live ? closeUp(size, pane, face.points) : fill(size, pane)
    brush.save()
    if (live) {
      brush.translate(pane.width, 0)
      brush.scale(-1, 1)
    }
    brush.drawImage(picture, crop.x, crop.y, crop.width, crop.height, 0, 0, pane.width, pane.height)
    if (face && this.lines) trace(brush, face.points, placed(crop, size, pane), Math.max(1.5, pane.width / 300))
    brush.restore()
  }

  private drawMask(): void {
    const brush = pen(this.mask)
    if (!brush || !this.scene?.face) return
    const { picture, face, live } = this.scene
    const pane = { width: this.mask.clientWidth, height: this.mask.clientHeight }
    const style = getComputedStyle(this.mask)
    const colour = (name: string) => style.getPropertyValue(name).trim()
    const colours: Colours = { skin: colour('--skin'), ink: colour('--ink'), inside: colour('--inside') }
    brush.save()
    if (live) {
      brush.translate(pane.width, 0)
      brush.scale(-1, 1)
    }
    mask(brush, face.points, straightened(face.points, sizeOf(picture), pane), colours, Math.max(3, pane.height / 80))
    brush.restore()
  }

  /** The picture as it is on the screen, lines included. */
  capture(): Promise<Blob | null> {
    return new Promise((done) => {
      this.picture.toBlob(done, 'image/png')
    })
  }
}
