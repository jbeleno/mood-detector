export class UnreadablePhotoError extends Error {}

const LONGEST_SIDE = 1280

/** Draws the photo at a reasonable size, already turned the way the phone that took it says. */
export async function loadPhoto(address: string): Promise<HTMLCanvasElement> {
  const photo = new Image()
  photo.src = address
  try {
    await photo.decode()
  } catch {
    throw new UnreadablePhotoError(address)
  }
  const scale = Math.min(1, LONGEST_SIDE / Math.max(photo.naturalWidth, photo.naturalHeight))
  const canvas = document.createElement('canvas')
  canvas.width = Math.max(1, Math.round(photo.naturalWidth * scale))
  canvas.height = Math.max(1, Math.round(photo.naturalHeight * scale))
  canvas.getContext('2d')?.drawImage(photo, 0, 0, canvas.width, canvas.height)
  return canvas
}

/** Opens a file of this device without sending it anywhere. */
export async function openPhoto(file: Blob): Promise<HTMLCanvasElement> {
  const address = URL.createObjectURL(file)
  try {
    return await loadPhoto(address)
  } finally {
    URL.revokeObjectURL(address)
  }
}
