export type CameraProblem = 'denied' | 'missing' | 'busy' | 'insecure' | 'unknown'
/** Why it went off on its own: nobody was looking at the page, or it was unplugged. */
export type CameraLoss = 'hidden' | 'unplugged'

export class CameraError extends Error {
  constructor(readonly problem: CameraProblem) {
    super(problem)
  }
}

const PROBLEMS: Record<string, CameraProblem> = {
  NotAllowedError: 'denied',
  SecurityError: 'denied',
  NotFoundError: 'missing',
  OverconstrainedError: 'missing',
  NotReadableError: 'busy',
  AbortError: 'busy',
}

/** Returns how to turn it off. `lost` is called when it goes off on its own. */
export async function openCamera(video: HTMLVideoElement, lost: (loss: CameraLoss) => void): Promise<() => void> {
  // Browsers only offer the camera on https and on localhost.
  if (!('mediaDevices' in navigator)) throw new CameraError('insecure')
  let stream: MediaStream
  try {
    stream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: 'user', width: { ideal: 1280 }, height: { ideal: 720 } },
      audio: false,
    })
  } catch (error) {
    throw new CameraError(PROBLEMS[(error as Error).name] ?? 'unknown')
  }
  const close = () => {
    document.removeEventListener('visibilitychange', leave)
    stream.getTracks().forEach((track) => {
      track.stop()
    })
    if (video.srcObject === stream) video.srcObject = null
  }
  const lose = (loss: CameraLoss) => {
    close()
    lost(loss)
  }
  const leave = () => {
    if (document.hidden) lose('hidden')
  }
  stream.getVideoTracks()[0]?.addEventListener('ended', () => {
    lose('unplugged')
  })
  if (document.hidden) {
    lose('hidden')
    return close
  }
  document.addEventListener('visibilitychange', leave)
  video.srcObject = stream
  try {
    await video.play()
  } catch (error) {
    close()
    throw error
  }
  return close
}
