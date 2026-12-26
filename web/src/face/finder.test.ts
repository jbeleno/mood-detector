import { FaceLandmarker } from '@mediapipe/tasks-vision'
import { expect, test, vi } from 'vitest'
import { BROWS, EYES, LIPS, MOUTH, OVAL } from './features'
import { FaceFinder, largest } from './finder'

const SIZE = { width: 100, height: 100 }
const corner = (size: number) => [
  { x: 0, y: 0, z: 0, visibility: 1 },
  { x: size, y: size, z: 0, visibility: 1 },
]
const shapes = (score: number) => ({
  categories: [{ categoryName: 'mouthSmileLeft', score, index: 0, displayName: '' }],
  headIndex: 0,
  headName: '',
})

test('of several faces it reads the largest', () => {
  const face = largest({ faceLandmarks: [corner(0.1), corner(0.4), corner(0.2)], faceBlendshapes: [shapes(0.1), shapes(0.9), shapes(0.2)] }, SIZE)
  expect(face?.gestures).toMatchObject({ mouthSmileLeft: 0.9 })
  expect(face?.among).toBe(3)
})

test('it follows one face in a video, looks for several in a photo and asks no other computer', async () => {
  const setOptions = vi.fn(() => Promise.resolve())
  const seen = () => ({ faceLandmarks: [], faceBlendshapes: [] })
  const open = vi
    .spyOn(FaceLandmarker, 'createFromOptions')
    .mockResolvedValue({ setOptions, detect: seen, detectForVideo: seen } as unknown as FaceLandmarker)
  const finder = await FaceFinder.open()
  expect(JSON.stringify(open.mock.calls)).not.toMatch(/https?:/)
  await finder.inPhoto(document.createElement('canvas'))
  expect(setOptions).not.toHaveBeenCalled()
  await finder.inVideo(document.createElement('video'), 1)
  await finder.inVideo(document.createElement('video'), 2)
  await finder.inPhoto(document.createElement('canvas'))
  expect(setOptions.mock.calls).toEqual([
    [{ runningMode: 'VIDEO', numFaces: 1 }],
    [{ runningMode: 'IMAGE', numFaces: 5 }],
  ])
})

test('without faces there is nothing to read', () => {
  expect(largest({ faceLandmarks: [], faceBlendshapes: [] }, SIZE)).toBeNull()
})

test('the lines that are drawn are the ones MediaPipe names', () => {
  const points = (edges: { start: number; end: number }[]) => new Set(edges.flatMap(({ start, end }) => [start, end]))
  const same = (list: number[], edges: { start: number; end: number }[]) => {
    expect(new Set(list)).toEqual(points(edges))
  }
  same(OVAL, FaceLandmarker.FACE_LANDMARKS_FACE_OVAL)
  same([...LIPS, ...MOUTH], FaceLandmarker.FACE_LANDMARKS_LIPS)
  same(EYES[0] ?? [], FaceLandmarker.FACE_LANDMARKS_RIGHT_EYE)
  same(EYES[1] ?? [], FaceLandmarker.FACE_LANDMARKS_LEFT_EYE)
  same(BROWS[0] ?? [], FaceLandmarker.FACE_LANDMARKS_RIGHT_EYEBROW)
  same(BROWS[1] ?? [], FaceLandmarker.FACE_LANDMARKS_LEFT_EYEBROW)
})
