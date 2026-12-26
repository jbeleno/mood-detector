import { expect, test, vi } from 'vitest'
import { loadPhoto, openPhoto } from './photo'

test('a huge photo is made smaller and keeps its shape', async () => {
  vi.spyOn(HTMLImageElement.prototype, 'naturalWidth', 'get').mockReturnValue(8000)
  vi.spyOn(HTMLImageElement.prototype, 'naturalHeight', 'get').mockReturnValue(4000)
  expect(await loadPhoto('huge.jpg')).toMatchObject({ width: 1280, height: 640 })
})

test.each(['me.jpg', 'broken.jpg'])('the browser lets go of %s once it is read', async (name) => {
  const letGo = vi.spyOn(URL, 'revokeObjectURL')
  await openPhoto(new File(['x'], name)).catch(() => null)
  expect(letGo).toHaveBeenCalledWith(`blob:${name}`)
})
