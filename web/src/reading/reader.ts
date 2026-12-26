/** Turns the gestures of a face into one of four faces, with the weights that `python -m mood.reproduce` learned. */

export const FACES = ['happy', 'sad', 'angry', 'neutral'] as const
export type FaceKind = (typeof FACES)[number]
/** The reader also learned from faces that are none of the four, and that is what makes it doubt. */
const ANSWERS = [...FACES, 'unclear'] as const
type Answer = (typeof ANSWERS)[number]
export type Gestures = Readonly<Record<string, number>>

export interface Weights {
  gestures: string[]
  middle: number[]
  spread: number[]
  weights: Record<Answer, number[]>
  start: Record<Answer, number>
  sureFrom: number
}

export interface Reading {
  kind: FaceKind
  sure: boolean
  /** How much it looks like each one. What is missing up to one is doubt. */
  shares: Record<FaceKind, number>
  /** What pushes most towards that face, the strongest first. */
  because: Reason[]
}

export interface Reason {
  gesture: string
  /** Whether it is because there is more of it than usual, or less. */
  more: boolean
}

export function decide(shares: Record<FaceKind, number>, sureFrom: number): Pick<Reading, 'kind' | 'sure'> {
  const kind = FACES.reduce((best, face) => (shares[face] > shares[best] ? face : best))
  return { kind, sure: shares[kind] >= sureFrom }
}

/** A gesture that each side of the face makes on its own counts as the average of both. */
function amount(gestures: Gestures, name: string): number {
  return gestures[name] ?? ((gestures[`${name}Left`] ?? 0) + (gestures[`${name}Right`] ?? 0)) / 2
}

export function read(gestures: Gestures, model: Weights): Reading {
  const scaled = model.gestures.map(
    (name, i) => (amount(gestures, name) - (model.middle[i] ?? 0)) / (model.spread[i] || 1),
  )
  const scores = ANSWERS.map((answer) =>
    scaled.reduce((sum, value, i) => sum + value * (model.weights[answer][i] ?? 0), model.start[answer]),
  )
  const highest = Math.max(...scores)
  const parts = scores.map((score) => Math.exp(score - highest))
  const whole = parts.reduce((sum, part) => sum + part, 0)
  const shares = Object.fromEntries(FACES.map((face, i) => [face, (parts[i] ?? 0) / whole])) as Reading['shares']
  const answer = decide(shares, model.sureFrom)
  return { ...answer, shares, because: reasons(answer.kind, scaled, model) }
}

function reasons(kind: FaceKind, scaled: number[], model: Weights): Reason[] {
  return model.gestures
    .map((gesture, i) => ({ gesture, push: (scaled[i] ?? 0) * (model.weights[kind][i] ?? 0), more: (scaled[i] ?? 0) > 0 }))
    .filter(({ push }) => push > 0)
    .sort((a, b) => b.push - a.push)
    .map(({ gesture, more }) => ({ gesture, more }))
}
