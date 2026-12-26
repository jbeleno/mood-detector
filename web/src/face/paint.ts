/** Draws the lines that the reading looks at: thin over the picture, and filled in on their own. */

import { BROWS, EYES, LIPS, MOUTH, NOSE, NOSTRILS, OVAL, PUPILS } from './features'
import type { Point } from './geometry'

type Pen = CanvasRenderingContext2D
type Place = (point: Point) => Point

/** A smooth curve through those points. */
function curve(pen: Pen, points: Point[], closed: boolean): void {
  const middle = (a: Point, b: Point): Point => ({ x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 })
  const [first, second] = points
  const last = points.at(-1)
  if (!first || !second || !last) return
  const start = closed ? middle(last, first) : first
  pen.beginPath()
  pen.moveTo(start.x, start.y)
  points.forEach((point, i) => {
    const next = points[i + 1] ?? (closed ? first : point)
    const end = middle(point, next)
    pen.quadraticCurveTo(point.x, point.y, end.x, end.y)
  })
  if (closed) pen.closePath()
}

export function trace(pen: Pen, points: Point[], place: Place, width: number): void {
  const at = (list: number[]) => list.flatMap((i) => points[i] ?? []).map(place)
  pen.lineJoin = pen.lineCap = 'round'
  for (const [color, thickness] of [
    ['rgb(0 0 0 / 0.45)', width * 2],
    ['#fff', width],
  ] as const) {
    pen.strokeStyle = color
    pen.lineWidth = thickness
    for (const list of [...BROWS, ...EYES, LIPS, MOUTH]) {
      curve(pen, at(list), true)
      pen.stroke()
    }
  }
}

export interface Colours {
  skin: string
  ink: string
  inside: string
}

export function mask(pen: Pen, points: Point[], place: Place, colours: Colours, width: number): void {
  const at = (list: number[]) => list.flatMap((i) => points[i] ?? []).map(place)
  const paint = (list: number[], colour: string) => {
    curve(pen, at(list), true)
    pen.fillStyle = colour
    pen.fill()
  }
  pen.lineJoin = pen.lineCap = 'round'
  paint(OVAL, colours.skin)
  for (const brow of BROWS) paint(brow, colours.ink)
  EYES.forEach((eye, i) => {
    paint(eye, colours.inside)
    const [pupil] = at(PUPILS.slice(i, i + 1))
    if (!pupil) return
    pen.save()
    curve(pen, at(eye), true)
    pen.clip()
    pen.beginPath()
    pen.arc(pupil.x, pupil.y, width * 2.2, 0, Math.PI * 2)
    pen.fillStyle = colours.ink
    pen.fill()
    pen.restore()
  })
  paint(LIPS, colours.ink)
  paint(MOUTH, colours.inside)
  pen.strokeStyle = colours.ink
  pen.lineWidth = width
  for (const line of [NOSE.slice(3), NOSTRILS]) {
    curve(pen, at(line), false)
    pen.stroke()
  }
}
