/** An element of index.html, or a clear error if the page and the code do not match. */
export function element<T extends HTMLElement>(id: string, kind: new () => T): T {
  const found = document.getElementById(id)
  if (!(found instanceof kind)) throw new Error(`index.html needs a ${kind.name} with id "${id}"`)
  return found
}

/** Gives a canvas as many pixels as the screen shows, and a pen that measures in CSS pixels. */
export function pen(canvas: HTMLCanvasElement): CanvasRenderingContext2D | null {
  const density = Math.min(window.devicePixelRatio || 1, 2)
  const { clientWidth, clientHeight } = canvas
  const [width, height] = [Math.round(clientWidth * density), Math.round(clientHeight * density)]
  if (canvas.width !== width || canvas.height !== height) {
    canvas.width = width
    canvas.height = height
  }
  const context = canvas.getContext('2d')
  context?.setTransform(density, 0, 0, density, 0, 0)
  context?.clearRect(0, 0, clientWidth, clientHeight)
  return context
}
