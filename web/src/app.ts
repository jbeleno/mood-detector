import type { Face, FaceFinder } from './face/finder'
import { read, type Reading, type Weights } from './reading/reader'
import { Session } from './reading/session'
import { Steady } from './reading/steady'
import { CameraError, openCamera, type CameraLoss } from './sources/camera'
import type { Example } from './sources/examples'
import { loadPhoto, openPhoto } from './sources/photo'
import { download } from './view/download'
import { element } from './view/elements'
import { listExamples, showCredit } from './view/gallery'
import { Stage, seenIn } from './view/stage'
import { showSession } from './view/timeline'
import { CAMERA_LOST, CAMERA_PROBLEMS } from './view/words'

type Finder = Pick<FaceFinder, 'inPhoto' | 'inVideo'>
/** A camera loses the face for a frame now and then, on a quick turn: that is not an empty chair. */
const LOST_MS = 400

export class App {
  private readonly stage = new Stage()
  private readonly video = element('video', HTMLVideoElement)
  private readonly cameraButton = element('camera', HTMLButtonElement)
  private readonly problem = element('problem', HTMLParagraphElement)
  private readonly timeline = element('timeline', HTMLDivElement)
  private readonly steady: Steady
  private session = new Session()
  private finder: Promise<Finder> | null = null
  private closeCamera: (() => void) | null = null
  /** Each new picture gets a number, so that a slow answer to an old one is dropped. */
  private turn = 0

  constructor(
    private readonly openFinder: () => Promise<Finder>,
    private readonly weights: Weights,
  ) {
    this.steady = new Steady(weights.sureFrom)
    listExamples((example) => void this.showExample(example))
    this.cameraButton.addEventListener('click', () => void (this.closeCamera ? this.stopCamera() : this.startCamera()))
    const file = element('file', HTMLInputElement)
    file.addEventListener('change', () => {
      const [chosen] = file.files ?? []
      file.value = ''
      if (chosen) void this.showPhoto(() => openPhoto(chosen))
    })
    const lines = element('lines', HTMLInputElement)
    lines.addEventListener('change', () => {
      this.stage.lines = lines.checked
      this.stage.draw()
    })
    element('restart', HTMLButtonElement).addEventListener('click', () => {
      this.session = new Session()
      showSession(this.session)
    })
    element('capture', HTMLButtonElement).addEventListener('click', () => void this.saveCapture())
    window.addEventListener('resize', () => {
      this.stage.draw()
    })
  }

  async showExample(example: Example): Promise<void> {
    await this.showPhoto(() => loadPhoto(example.file), example)
  }

  private async showPhoto(load: () => Promise<HTMLCanvasElement>, example?: Example): Promise<void> {
    this.stopCamera()
    const turn = ++this.turn
    this.tell(null)
    showCredit(example)
    let photo: HTMLCanvasElement
    try {
      photo = await load()
    } catch {
      if (turn !== this.turn) return
      this.stage.wait(null, 'Sin foto')
      this.tell('No he podido abrir esa imagen. Prueba con un JPG, PNG o WebP.')
      return
    }
    if (turn !== this.turn) return
    this.stage.wait(photo, 'Preparando el lector…')
    const finder = await this.ready()
    if (!finder || turn !== this.turn) return
    try {
      const face = await finder.inPhoto(photo)
      if (turn === this.turn) this.stage.show({ picture: photo, live: false, face, reading: this.read(face) })
    } catch {
      if (turn === this.turn) this.breakDown()
    }
  }

  private async startCamera(): Promise<void> {
    const turn = ++this.turn
    this.tell(null)
    this.cameraButton.disabled = true
    this.stage.wait(null, 'Abriendo la cámara…')
    const lost = (loss: CameraLoss) => {
      if (turn === this.turn) this.loseCamera(loss)
    }
    showCredit()
    try {
      const [close, finder] = await Promise.all([openCamera(this.video, lost), this.ready()])
      if (!finder || turn !== this.turn) {
        close()
        return
      }
      this.closeCamera = close
    } catch (error) {
      if (turn !== this.turn) return
      this.stage.wait(null, 'Sin cámara')
      this.tell(CAMERA_PROBLEMS[error instanceof CameraError ? error.problem : 'unknown'])
      return
    } finally {
      this.cameraButton.disabled = false
    }
    this.steady.forget()
    this.session = new Session()
    this.setLive(true)
    void this.follow(turn)
  }

  private stopCamera(): void {
    if (!this.closeCamera) return
    this.turn++
    this.closeCamera()
    this.closeCamera = null
    this.setLive(false)
    this.stage.wait(null, 'Cámara apagada')
  }

  /** It may go off while it is still opening, when there is nothing to stop yet. */
  private loseCamera(loss: CameraLoss): void {
    this.turn++
    this.stopCamera()
    this.stage.wait(null, 'Cámara apagada')
    this.tell(CAMERA_LOST[loss])
    this.cameraButton.disabled = false
    if (loss === 'hidden') this.cameraButton.textContent = 'Volver a encender la cámara'
  }

  private setLive(live: boolean): void {
    this.cameraButton.textContent = live ? 'Apagar la cámara' : 'Usar mi cámara'
    this.timeline.hidden = !live
    element('capture', HTMLButtonElement).hidden = !live
  }

  /** Reads one frame after another while the camera is on. */
  private async follow(turn: number): Promise<void> {
    const finder = await this.ready()
    let seenFrame = -1
    let lastFace = -LOST_MS
    const next = async (now: number): Promise<void> => {
      if (!finder || turn !== this.turn) return
      if (this.video.currentTime !== seenFrame) {
        seenFrame = this.video.currentTime
        let face: Face | null
        try {
          face = await finder.inVideo(this.video, now)
        } catch {
          if (turn !== this.turn) return
          this.stopCamera()
          this.breakDown()
          return
        }
        if (turn !== this.turn) return
        if (face) lastFace = now
        if (face || now - lastFace >= LOST_MS) this.showLive(face, now)
        else this.stage.draw()
      }
      requestAnimationFrame((time) => void next(time))
    }
    requestAnimationFrame((time) => void next(time))
  }

  private showLive(face: Face | null, now: number): void {
    const reading = this.read(face)
    if (!reading) this.steady.forget()
    const scene = { picture: this.video, live: true, face, reading: reading && this.steady.add(reading, now) }
    this.stage.show(scene)
    this.session.add(seenIn(scene), now)
    showSession(this.session)
  }

  private read(face: Face | null): Reading | null {
    return face && read(face.gestures, this.weights)
  }

  private async ready(): Promise<Finder | null> {
    this.finder ??= this.openFinder()
    try {
      return await this.finder
    } catch {
      this.breakDown()
      return null
    }
  }

  /** The next attempt opens the reader again. */
  private breakDown(): void {
    this.finder = null
    this.stage.wait(null, 'Sin lector')
    this.tell('El lector de caras no ha podido cargar o ha fallado. Elige otra vez una foto o la cámara.')
  }

  private async saveCapture(): Promise<void> {
    const picture = await this.stage.capture()
    if (picture) download(picture, `mood-${new Date().toISOString().slice(0, 19).replaceAll(':', '-')}.png`)
  }

  private tell(problem: string | null): void {
    this.problem.hidden = problem === null
    this.problem.textContent = problem
  }
}
