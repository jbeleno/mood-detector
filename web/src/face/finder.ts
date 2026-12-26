/** Finds faces with MediaPipe. Its files are served with the page: nothing is asked of another computer. */

import { FaceLandmarker, type FaceLandmarkerResult } from '@mediapipe/tasks-vision'
import loader from '@mediapipe/tasks-vision/vision_wasm_internal.js?url'
import binary from '@mediapipe/tasks-vision/vision_wasm_internal.wasm?url'
import type { Gestures } from '../reading/reader'
import type { Size } from './geometry'
import { shapeOf, type Point3 } from './shape'

export interface Face {
  points: Point3[]
  gestures: Gestures
  /** How many faces there were; this one is the largest. */
  among: number
}

type Mode = 'IMAGE' | 'VIDEO'
const FACES_IN_A_PHOTO = 5

export class FaceFinder {
  private mode: Mode = 'IMAGE'

  private constructor(private readonly landmarker: FaceLandmarker) {}

  static async open(): Promise<FaceFinder> {
    const landmarker = await FaceLandmarker.createFromOptions(
      { wasmLoaderPath: loader, wasmBinaryPath: binary },
      {
        // On the processor the gestures match the ones measured in Python; on the graphics card they do not.
        baseOptions: { modelAssetPath: `${import.meta.env.BASE_URL}model/face_landmarker.task`, delegate: 'CPU' },
        runningMode: 'IMAGE',
        numFaces: FACES_IN_A_PHOTO,
        outputFaceBlendshapes: true,
      },
    )
    return new FaceFinder(landmarker)
  }

  async inPhoto(photo: HTMLCanvasElement): Promise<Face | null> {
    await this.use('IMAGE')
    return largest(this.landmarker.detect(photo), photo)
  }

  async inVideo(video: HTMLVideoElement, now: number): Promise<Face | null> {
    await this.use('VIDEO')
    const size = { width: video.videoWidth, height: video.videoHeight }
    return largest(this.landmarker.detectForVideo(video, now), size)
  }

  private async use(mode: Mode): Promise<void> {
    if (this.mode === mode) return
    this.mode = mode
    await this.landmarker.setOptions({ runningMode: mode, numFaces: mode === 'VIDEO' ? 1 : FACES_IN_A_PHOTO })
  }
}

type Found = Pick<FaceLandmarkerResult, 'faceLandmarks' | 'faceBlendshapes'>

export function largest(result: Found, picture: Size): Face | null {
  let best: Face | null = null
  let size = 0
  result.faceLandmarks.forEach((points, i) => {
    const area = spread(points.map(({ x }) => x)) * spread(points.map(({ y }) => y))
    if (area <= size) return
    size = area
    const shapes = result.faceBlendshapes[i]?.categories ?? []
    const scores = Object.fromEntries(shapes.map(({ categoryName, score }) => [categoryName, score]))
    best = { points, gestures: { ...scores, ...shapeOf(points, picture) }, among: result.faceLandmarks.length }
  })
  return best
}

const spread = (values: number[]): number => Math.max(...values) - Math.min(...values)
