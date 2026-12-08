// The API paints the pixels outside the synthetic cloud of an agreement map in opaque near-black (#1f1f1f). On a
// paper page that black slab is the heaviest mass and reads as data, so it is keyed out client-side to transparent:
// the tile's checkerboard (the app's "not scored / no data" convention) then shows through.
import { useEffect, useState } from 'react'

export const NOT_SCORED_RGB: [number, number, number] = [31, 31, 31]

/** Make every pixel within `tol` of `rgb` fully transparent (in place). Returns how many pixels were keyed out. */
export function keyOutPixels(data: Uint8ClampedArray, rgb: [number, number, number] = NOT_SCORED_RGB, tol = 3): number {
  let n = 0
  for (let i = 0; i < data.length; i += 4) {
    if (Math.abs(data[i] - rgb[0]) <= tol && Math.abs(data[i + 1] - rgb[1]) <= tol && Math.abs(data[i + 2] - rgb[2]) <= tol) {
      data[i + 3] = 0
      n++
    }
  }
  return n
}

const cache = new Map<string, Promise<string>>()

async function keyOut(url: string): Promise<string> {
  const img = new Image()
  img.src = url
  await img.decode()
  const c = document.createElement('canvas')
  c.width = img.naturalWidth
  c.height = img.naturalHeight
  const ctx = c.getContext('2d')
  if (!ctx) return url
  ctx.drawImage(img, 0, 0)
  const d = ctx.getImageData(0, 0, c.width, c.height)
  keyOutPixels(d.data)
  ctx.putImageData(d, 0, 0)
  const blob: Blob | null = await new Promise((r) => c.toBlob(r, 'image/png'))
  return blob ? URL.createObjectURL(blob) : url
}

/** The agreement image with the not-scored area made transparent; the original url until that is ready or if it fails. */
export function useKeyedOut(url: string | null | undefined): string | null | undefined {
  const [out, setOut] = useState(url)
  useEffect(() => {
    setOut(url)
    if (!url) return
    let live = true
    if (!cache.has(url)) cache.set(url, keyOut(url).catch(() => url))
    cache.get(url)!.then((u) => live && setOut(u))
    return () => {
      live = false
    }
  }, [url])
  return out
}
