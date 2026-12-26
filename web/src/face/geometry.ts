import { EYE_CORNERS, OVAL } from './features'

export interface Point {
  x: number
  y: number
}
export interface Size {
  width: number
  height: number
}
export interface Crop extends Size {
  x: number
  y: number
}

/** The part of a picture that fills a pane of that shape, as large as possible around its centre. */
export function fill(picture: Size, pane: Size): Crop {
  const scale = Math.min(picture.width / pane.width, picture.height / pane.height)
  const width = pane.width * scale
  const height = pane.height * scale
  return { x: (picture.width - width) / 2, y: (picture.height - height) / 2, width, height }
}

/** The same, but close enough to the face to see it. */
export function closeUp(picture: Size, pane: Size, points: Point[], faceShare = 0.6): Crop {
  const widest = fill(picture, pane)
  const oval = OVAL.flatMap((i) => points[i] ?? [])
  const top = Math.min(...oval.map(({ y }) => y)) * picture.height
  const bottom = Math.max(...oval.map(({ y }) => y)) * picture.height
  const left = Math.min(...oval.map(({ x }) => x)) * picture.width
  const right = Math.max(...oval.map(({ x }) => x)) * picture.width
  const shape = pane.width / pane.height
  const height = Math.min(widest.height, Math.max((bottom - top) / faceShare, (right - left) / faceShare / shape))
  const width = height * shape
  const within = (middle: number, size: number, limit: number) => Math.min(Math.max(middle - size / 2, 0), limit - size)
  return {
    x: within((left + right) / 2, width, picture.width),
    y: within((top + bottom) / 2, height, picture.height),
    width,
    height,
  }
}

/** Puts a point of the picture (0 to 1) in the pane that shows that crop. */
export function placed(crop: Crop, picture: Size, pane: Size): (point: Point) => Point {
  return ({ x, y }) => ({
    x: ((x * picture.width - crop.x) / crop.width) * pane.width,
    y: ((y * picture.height - crop.y) / crop.height) * pane.height,
  })
}

/** Straightens the head and centres it in the pane, whatever its size and position in the picture. */
export function straightened(points: Point[], picture: Size, pane: Size): (point: Point) => Point {
  const real = ({ x, y }: Point): Point => ({ x: x * picture.width, y: y * picture.height })
  const [left, right] = EYE_CORNERS.map((i) => real(points[i] ?? { x: 0, y: 0 })) as [Point, Point]
  const tilt = Math.atan2(right.y - left.y, right.x - left.x)
  const turn = ({ x, y }: Point): Point => ({
    x: x * Math.cos(-tilt) - y * Math.sin(-tilt),
    y: x * Math.sin(-tilt) + y * Math.cos(-tilt),
  })
  const oval = OVAL.flatMap((i) => points[i] ?? []).map((point) => turn(real(point)))
  const xs = oval.map(({ x }) => x)
  const ys = oval.map(({ y }) => y)
  const [top, bottom, start, end] = [Math.min(...ys), Math.max(...ys), Math.min(...xs), Math.max(...xs)]
  const scale = Math.min((pane.height * 0.7) / (bottom - top), (pane.width * 0.85) / (end - start))
  return (point) => {
    const { x, y } = turn(real(point))
    return {
      x: (x - (start + end) / 2) * scale + pane.width / 2,
      y: (y - (top + bottom) / 2) * scale + pane.height / 2,
    }
  }
}
