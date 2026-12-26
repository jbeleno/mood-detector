import { screen, waitFor } from '@testing-library/dom'
import userEvent from '@testing-library/user-event'
import { expect, test, vi } from 'vitest'
import { App } from './app'
import type { Face } from './face/finder'
import type { Weights } from './reading/reader'
import { EXAMPLES } from './sources/examples'

const points = Array.from({ length: 478 }, (_, i) => ({ x: 0.4 + (i % 20) / 100, y: 0.4 + (i % 23) / 100, z: 0 }))
const SMILE: Face = {
  points,
  gestures: { mouthSmileLeft: 0.9, mouthSmileRight: 0.9, cheekSquintLeft: 0.4, cheekSquintRight: 0.4 },
  among: 1,
}
// The weights of the page change every time it learns again; what the page does with them does not.
const weights: Weights = {
  gestures: ['mouthSmile'],
  middle: [0.2],
  spread: [0.2],
  weights: { happy: [3], sad: [-1], angry: [-1], neutral: [-1], unclear: [0] },
  start: { happy: 0, sad: 0, angry: 0, neutral: 0, unclear: 0 },
  sureFrom: 0.5,
}
const [first] = EXAMPLES as [(typeof EXAMPLES)[number]]

function finder(face: Face | null = SMILE) {
  return { inPhoto: vi.fn(() => Promise.resolve(face)), inVideo: vi.fn(() => Promise.resolve(face)) }
}

function camera(answer: () => Promise<MediaStream>) {
  vi.stubGlobal('navigator', Object.assign(Object.create(navigator) as Navigator, { mediaDevices: { getUserMedia: answer } }))
}

function oneTrack() {
  const track = { stop: vi.fn(), addEventListener: vi.fn<(event: string, listener: () => void) => void>() }
  return { ...track, stream: { getTracks: () => [track], getVideoTracks: () => [track] } as unknown as MediaStream }
}

test('an example is read on its own, and says whose photo it is', async () => {
  await new App(() => Promise.resolve(finder()), weights).showExample(first)
  expect(screen.getByRole('status')).toHaveTextContent('Cara alegre')
  expect(document.body.dataset.seen).toBe('happy')
  expect(screen.getByRole('link')).toHaveAttribute('href', first.page)
  expect(screen.getByRole('button', { name: first.about })).toHaveAttribute('aria-pressed', 'true')
})

test('your own photo is opened here, without sending it', async () => {
  const asked = vi.fn()
  vi.stubGlobal('fetch', asked)
  new App(() => Promise.resolve(finder()), weights)
  await userEvent.upload(screen.getByLabelText('Abrir una foto'), new File(['x'], 'me.jpg', { type: 'image/jpeg' }))
  await waitFor(() => {
    expect(screen.getByRole('status')).toHaveTextContent('Cara alegre')
  })
  expect(asked).not.toHaveBeenCalled()
})

test('a doubt is said as a doubt, with the two faces it could be', async () => {
  const half: Face = { ...SMILE, gestures: { mouthSmileLeft: 0.2, mouthSmileRight: 0.2 } }
  const close: Weights = { ...weights, start: { ...weights.start, happy: 0.3, neutral: 0.2 } }
  await new App(() => Promise.resolve(finder(half)), close).showExample(first)
  expect(screen.getByRole('status')).toHaveTextContent(/^Quizá alegre$/)
  expect(screen.getByText(/^No lo veo claro: entre alegre y neutra/)).toBeVisible()
  expect(document.body.dataset.seen).toBe('unsure')
})

test('a file that is not a picture is explained', async () => {
  new App(() => Promise.resolve(finder()), weights)
  await userEvent.upload(screen.getByLabelText('Abrir una foto'), new File(['x'], 'broken.png', { type: 'image/png' }))
  expect(await screen.findByRole('alert')).toHaveTextContent('No he podido abrir esa imagen')
})

test('with several faces it says which one it reads', async () => {
  await new App(() => Promise.resolve(finder({ ...SMILE, among: 2 })), weights).showExample(first)
  expect(screen.getByText(/Hay 2 caras: leo la más grande/)).toBeVisible()
})

test('a photo without faces says what to try', async () => {
  await new App(() => Promise.resolve(finder(null)), weights).showExample(first)
  expect(screen.getByRole('status')).toHaveTextContent('No veo ninguna cara')
  expect(screen.getByText(/foto de frente/)).toBeVisible()
})

test('if the reader does not load it can be tried again', async () => {
  const open = vi.fn().mockRejectedValueOnce(new Error('offline')).mockResolvedValue(finder())
  const app = new App(open, weights)
  await app.showExample(first)
  expect(screen.getByRole('alert')).toHaveTextContent('no ha podido cargar')
  await app.showExample(first)
  expect(screen.getByRole('status')).toHaveTextContent('Cara alegre')
  expect(screen.queryByRole('alert')).toBeNull()
})

test('a slow answer to an old photo does not replace the new one', async () => {
  let answer: (face: Face | null) => void = () => undefined
  const reader = finder()
  reader.inPhoto.mockReturnValueOnce(new Promise((done) => (answer = done)))
  const app = new App(() => Promise.resolve(reader), weights)
  const old = app.showExample(first)
  await vi.waitFor(() => {
    expect(reader.inPhoto).toHaveBeenCalled()
  })
  await app.showExample(first)
  answer(null)
  await old
  expect(screen.getByRole('status')).toHaveTextContent('Cara alegre')
})

test.each([
  ['NotAllowedError', 'no tiene permiso'],
  ['NotFoundError', 'No encuentro ninguna cámara'],
  ['NotReadableError', 'Otro programa'],
])('%s is explained in plain words', async (name, words) => {
  camera(() => Promise.reject(Object.assign(new Error(name), { name })))
  new App(() => Promise.resolve(finder()), weights)
  await userEvent.click(screen.getByRole('button', { name: 'Usar mi cámara' }))
  expect(await screen.findByRole('alert')).toHaveTextContent(words)
  expect(screen.getByRole('button', { name: 'Usar mi cámara' })).toBeEnabled()
})

test('without https there is no camera, and it says so', async () => {
  new App(() => Promise.resolve(finder()), weights)
  await userEvent.click(screen.getByRole('button', { name: 'Usar mi cámara' }))
  expect(await screen.findByRole('alert')).toHaveTextContent('https')
})

test('turning the camera off releases it', async () => {
  const track = oneTrack()
  camera(() => Promise.resolve(track.stream))
  vi.spyOn(HTMLMediaElement.prototype, 'play').mockResolvedValue()
  new App(() => Promise.resolve(finder()), weights)
  await userEvent.click(screen.getByRole('button', { name: 'Usar mi cámara' }))
  await waitFor(() => {
    expect(screen.getByRole('status')).toHaveTextContent('Cara alegre')
  })
  expect(screen.getByRole('button', { name: 'Guardar captura' })).toBeVisible()
  expect(screen.getByText(/Empezar de cero/)).toBeVisible()
  await userEvent.click(screen.getByRole('button', { name: 'Apagar la cámara' }))
  expect(track.stop).toHaveBeenCalledOnce()
  expect(document.querySelector('video')?.srcObject).toBeNull()
  expect(screen.queryByRole('button', { name: 'Guardar captura' })).toBeNull()
})

test('choosing a photo turns the camera off', async () => {
  const track = oneTrack()
  camera(() => Promise.resolve(track.stream))
  vi.spyOn(HTMLMediaElement.prototype, 'play').mockResolvedValue()
  const app = new App(() => Promise.resolve(finder()), weights)
  await userEvent.click(screen.getByRole('button', { name: 'Usar mi cámara' }))
  await screen.findByRole('button', { name: 'Apagar la cámara' })
  await app.showExample(first)
  expect(track.stop).toHaveBeenCalledOnce()
})

test('a camera that opens after choosing a photo is turned off at once', async () => {
  const track = oneTrack()
  let give: (stream: MediaStream) => void = () => undefined
  camera(() => new Promise((done) => (give = done)))
  vi.spyOn(HTMLMediaElement.prototype, 'play').mockResolvedValue()
  const app = new App(() => Promise.resolve(finder()), weights)
  await userEvent.click(screen.getByRole('button', { name: 'Usar mi cámara' }))
  await app.showExample(first)
  give(track.stream)
  await waitFor(() => {
    expect(track.stop).toHaveBeenCalledOnce()
  })
  expect(screen.getByRole('status')).toHaveTextContent('Cara alegre')
})

test('a camera that cannot play is turned off', async () => {
  const track = oneTrack()
  camera(() => Promise.resolve(track.stream))
  vi.spyOn(HTMLMediaElement.prototype, 'play').mockRejectedValue(new Error('no'))
  new App(() => Promise.resolve(finder()), weights)
  await userEvent.click(screen.getByRole('button', { name: 'Usar mi cámara' }))
  expect(await screen.findByRole('alert')).toBeVisible()
  expect(track.stop).toHaveBeenCalledOnce()
})

test('unplugging the camera is explained', async () => {
  const track = oneTrack()
  camera(() => Promise.resolve(track.stream))
  vi.spyOn(HTMLMediaElement.prototype, 'play').mockResolvedValue()
  new App(() => Promise.resolve(finder()), weights)
  await userEvent.click(screen.getByRole('button', { name: 'Usar mi cámara' }))
  await screen.findByRole('button', { name: 'Apagar la cámara' })
  const [event, lost] = track.addEventListener.mock.calls[0] ?? []
  expect(event).toBe('ended')
  lost?.()
  expect(screen.getByRole('alert')).toHaveTextContent('desconectado')
  expect(screen.getByRole('button', { name: 'Usar mi cámara' })).toBeEnabled()
})

function hide(hidden: boolean) {
  vi.spyOn(document, 'hidden', 'get').mockReturnValue(hidden)
  document.dispatchEvent(new Event('visibilitychange'))
}

test('hiding the page turns the camera off, and coming back offers to turn it on again', async () => {
  const tracks = [oneTrack(), oneTrack()] as const
  const asked = vi.fn<() => Promise<MediaStream>>()
  asked.mockResolvedValueOnce(tracks[0].stream).mockResolvedValueOnce(tracks[1].stream)
  camera(asked)
  vi.spyOn(HTMLMediaElement.prototype, 'play').mockResolvedValue()
  new App(() => Promise.resolve(finder()), weights)
  await userEvent.click(screen.getByRole('button', { name: 'Usar mi cámara' }))
  await screen.findByRole('button', { name: 'Apagar la cámara' })

  hide(true)
  expect(tracks[0].stop).toHaveBeenCalled()
  expect(document.querySelector('video')?.srcObject).toBeNull()

  hide(false)
  expect(asked).toHaveBeenCalledOnce()
  expect(screen.getByRole('alert')).toHaveTextContent('He apagado la cámara')
  await userEvent.click(screen.getByRole('button', { name: 'Volver a encender la cámara' }))
  await screen.findByRole('button', { name: 'Apagar la cámara' })
  expect(tracks[1].stop).not.toHaveBeenCalled()
  expect(screen.queryByRole('alert')).toBeNull()
})

test('a camera that is still opening is turned off too if the page is hidden', async () => {
  const track = oneTrack()
  camera(() => Promise.resolve(track.stream))
  vi.spyOn(HTMLMediaElement.prototype, 'play').mockResolvedValue()
  new App(() => new Promise(() => undefined), weights)
  await userEvent.click(screen.getByRole('button', { name: 'Usar mi cámara' }))
  await waitFor(() => {
    expect(document.querySelector('video')?.srcObject).toBe(track.stream)
  })
  hide(true)
  expect(track.stop).toHaveBeenCalled()
  expect(screen.getByRole('button', { name: 'Volver a encender la cámara' })).toBeEnabled()
})

test('a camera that is allowed when the page is already hidden does not stay on', async () => {
  const track = oneTrack()
  let give: (stream: MediaStream) => void = () => undefined
  camera(() => new Promise((done) => (give = done)))
  const play = vi.spyOn(HTMLMediaElement.prototype, 'play').mockResolvedValue()
  new App(() => Promise.resolve(finder()), weights)
  await userEvent.click(screen.getByRole('button', { name: 'Usar mi cámara' }))
  hide(true)
  give(track.stream)
  await waitFor(() => {
    expect(track.stop).toHaveBeenCalled()
  })
  expect(play).not.toHaveBeenCalled()
  expect(screen.getByRole('button', { name: 'Volver a encender la cámara' })).toBeEnabled()
})

test('hiding the page does not touch the photo that was opened instead of the camera', async () => {
  const track = oneTrack()
  camera(() => Promise.resolve(track.stream))
  vi.spyOn(HTMLMediaElement.prototype, 'play').mockReturnValue(new Promise(() => undefined))
  const app = new App(() => Promise.resolve(finder()), weights)
  await userEvent.click(screen.getByRole('button', { name: 'Usar mi cámara' }))
  await app.showExample(first)
  hide(true)
  expect(track.stop).toHaveBeenCalled()
  expect(screen.getByRole('status')).toHaveTextContent('Cara alegre')
  expect(screen.queryByRole('alert')).toBeNull()
})

test('losing the face for one frame does not empty the page, losing it for longer does', async () => {
  const track = oneTrack()
  camera(() => Promise.resolve(track.stream))
  vi.spyOn(HTMLMediaElement.prototype, 'play').mockResolvedValue()
  vi.spyOn(HTMLMediaElement.prototype, 'currentTime', 'get').mockImplementation(() => performance.now())
  const reader = finder()
  new App(() => Promise.resolve(reader), weights)
  const said: string[] = []
  const status = screen.getByRole('status')
  new MutationObserver(() => said.push(status.textContent)).observe(status, { childList: true })
  await userEvent.click(screen.getByRole('button', { name: 'Usar mi cámara' }))
  await waitFor(() => {
    expect(status).toHaveTextContent('Cara alegre')
  })
  said.length = 0
  const before = reader.inVideo.mock.calls.length
  reader.inVideo.mockResolvedValueOnce(null)
  await waitFor(() => {
    expect(reader.inVideo.mock.calls.length).toBeGreaterThan(before + 5)
  })
  expect(said).toEqual([])
  reader.inVideo.mockResolvedValue(null)
  await waitFor(() => {
    expect(status).toHaveTextContent('No veo ninguna cara')
  })
  await userEvent.click(screen.getByRole('button', { name: 'Apagar la cámara' }))
})

test('if the reader breaks in the middle, it says so and lets go of the camera', async () => {
  const track = oneTrack()
  camera(() => Promise.resolve(track.stream))
  vi.spyOn(HTMLMediaElement.prototype, 'play').mockResolvedValue()
  const broken = finder()
  broken.inVideo.mockRejectedValue(new Error('graph'))
  broken.inPhoto.mockRejectedValue(new Error('graph'))
  const open = vi.fn().mockResolvedValueOnce(broken).mockResolvedValueOnce(broken).mockResolvedValue(finder())
  const app = new App(open, weights)
  await userEvent.click(screen.getByRole('button', { name: 'Usar mi cámara' }))
  expect(await screen.findByRole('alert')).toHaveTextContent('ha fallado')
  expect(track.stop).toHaveBeenCalledOnce()
  await app.showExample(first)
  expect(screen.getByRole('alert')).toHaveTextContent('ha fallado')
  await app.showExample(first)
  expect(screen.getByRole('status')).toHaveTextContent('Cara alegre')
})
