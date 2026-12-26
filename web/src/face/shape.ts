/**
 * Distances between points of a face that do not change with its size, its place or its tilt.
 * `src/mood/shape.py` computes the same ones, and a test compares both.
 */

import type { Gestures } from '../reading/reader'
import type { Size } from './geometry'

export interface Point3 {
  x: number
  y: number
  z: number
}
type Vector = [number, number, number]

const FOREHEAD = 10
const CHIN = 152
const CHEEKS = [234, 454] as const
const OUTER_EYES = [33, 263] as const
const INNER_EYES = [133, 362] as const
const UPPER_LIDS = [159, 386] as const
const LOWER_LIDS = [145, 374] as const
const INNER_BROWS = [107, 336] as const
const OUTER_BROWS = [70, 300] as const
const MOUTH_CORNERS = [61, 291] as const
const UPPER_LIP = 13
const LOWER_LIP = 14

const minus = (a: Vector, b: Vector): Vector => [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
const times = (a: Vector, by: number): Vector => [a[0] * by, a[1] * by, a[2] * by]
const dot = (a: Vector, b: Vector): number => a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
const length = (a: Vector): number => Math.hypot(...a)
const unit = (a: Vector): Vector => times(a, 1 / length(a))

export function shapeOf(points: Point3[], { width, height }: Size): Gestures {
  // MediaPipe gives the depth in the same scale as the width.
  const at = (place: number): Vector => {
    const { x, y, z } = points[place] ?? { x: 0, y: 0, z: 0 }
    return [x * width, y * height, z * width]
  }
  const between = ([a, b]: readonly [number, number]): Vector => minus(at(b), at(a))
  const across = unit(between(OUTER_EYES))
  const tall = minus(at(FOREHEAD), at(CHIN))
  const up = unit(minus(tall, times(across, dot(tall, across))))

  const level = (...places: number[]): number =>
    places.reduce((sum, place) => sum + dot(at(place), up), 0) / places.length / length(tall)
  const wide = (places: readonly [number, number]): number => dot(between(places), across) / length(between(CHEEKS))

  return {
    browGap: wide(INNER_BROWS),
    cornersUp: level(...MOUTH_CORNERS) - level(UPPER_LIP, LOWER_LIP),
    eyeOpening: level(...UPPER_LIDS) - level(...LOWER_LIDS),
    innerBrowHeight: level(...INNER_BROWS) - level(...INNER_EYES),
    lipsApart: level(UPPER_LIP) - level(LOWER_LIP),
    mouthWidth: wide(MOUTH_CORNERS),
    outerBrowHeight: level(...OUTER_BROWS) - level(...OUTER_EYES),
  }
}
