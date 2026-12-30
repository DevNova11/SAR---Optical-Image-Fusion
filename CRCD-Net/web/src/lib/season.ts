/** The season a date lies in matters twice: crops and leaves come and go without any change of land, and the models saw
 *  hardly more than one season (74 of the 92 training images lie within four weeks of 1 February). */
export const STUDY_DAY = '02-01'
/** North of this latitude 1 February is a day of snow and low sun; dates there start from the summer instead. */
export const NORTH = 35
export const NORTH_DAY = '07-01'
/** Days; a clear date is made from the images of so many days to either side. */
export const ONE_SEASON = 45

const DAYS = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
const dayOfYear = (md: string) => DAYS[Number(md.slice(0, 2)) - 1] + Number(md.slice(3, 5))
const apart = (a: string, b: string) => {
  const d = Math.abs(dayOfYear(a) - dayOfYear(b))
  return Math.min(d, 365 - d)
}

/** The day of the year to start from at this latitude. */
export const usualDay = (lat = 0) => (lat > NORTH ? NORTH_DAY : STUDY_DAY)

/** How many days of the year lie between the two dates that are furthest apart in it, whatever their years: 0 to 182. */
export function seasonGap(dates: string[]): number {
  const md = dates.map((d) => d.slice(5))
  return Math.max(0, ...md.flatMap((a, i) => md.slice(i + 1).map((b) => apart(a, b))))
}

/** What to keep in mind when dates of different seasons are compared, or null. */
export function seasonNote(dates: string[]): string | null {
  if (seasonGap(dates) <= ONE_SEASON) return null
  return `${dates.length === 2 ? 'The two' : 'These'} dates lie in different seasons, so crops and leaves can pass for change.`
}

/** The same for dates that are still to be chosen: what is good about them, or how to choose better ones. */
export function seasonAdvice(dates: string[], lat = 0): string {
  const mixed = seasonNote(dates)
  if (mixed) return `${mixed} The same day in other years avoids that.`
  const early = apart(dates[dates.length - 1].slice(5), STUDY_DAY) <= ONE_SEASON
  if (lat > NORTH) return early ? 'One season, but winter this far north: snow and a low sun can hide the ground.' : 'One season.'
  return early ? 'One season, as in most images the models learned from.' : 'One season. The models learned mostly from images of early February.'
}
