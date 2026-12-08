// The one-sentence takeaway of a method comparison, and the ranking behind it. Pure, so it is unit-tested.
import type { MethodId, MethodResult } from './api'

export const METHOD_SHORT: Record<MethodId, string> = {
  baseline: 'Gaussian fill',
  fusion: 'Fusion fill',
  cloud_aware: 'No fill',
}

export function shortMethod(m: MethodId | string): string {
  return METHOD_SHORT[m as MethodId] ?? m
}

export interface RankedMethod {
  method: MethodId
  name: string
  miou: number
  psnr: number | null
}

const finite = (v: unknown): v is number => typeof v === 'number' && Number.isFinite(v)

/** Methods that ran and were scored, best agreement with Dynamic World (hidden-pixel mIoU) first. */
export function rankMethods(methods: MethodResult[]): RankedMethod[] {
  return methods
    .filter((m) => m.status === 'ok' && finite(m.scores.miou_hidden))
    .map((m) => ({ method: m.method, name: shortMethod(m.method), miou: m.scores.miou_hidden as number, psnr: finite(m.scores.psnr_hidden) ? m.scores.psnr_hidden : null }))
    .sort((a, b) => b.miou - a.miou)
}

/** The claim for the yellow takeaway, or null when nothing was scored. Ties are judged at the shown precision (3 dp). */
export function takeawayClaim(ranked: RankedMethod[]): string | null {
  if (!ranked.length) return null
  if (ranked.length === 1) return `Only ${ranked[0].name} produced a scored map, so there is nothing to compare.`
  const [a, b] = ranked
  if (Math.round(a.miou * 1000) === Math.round(b.miou * 1000)) return `${a.name} and ${b.name} tie on the hidden pixels of this scene.`
  return `${a.name} agrees best with Dynamic World on the hidden pixels of this scene.`
}
