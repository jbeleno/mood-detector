import type { FaceKind, Reason } from '../reading/reader'
import type { Seen } from '../reading/session'
import type { CameraLoss, CameraProblem } from '../sources/camera'

export const NAMES: Record<Seen, string> = {
  happy: 'Cara alegre',
  sad: 'Cara triste',
  angry: 'Cara enfadada',
  neutral: 'Cara neutra',
  unsure: 'No lo veo claro',
  nobody: 'No veo ninguna cara',
}

export const SHORT: Record<FaceKind, string> = { happy: 'alegre', sad: 'triste', angry: 'enfadada', neutral: 'neutra' }

const GESTURES: Record<string, string> = {
  browDown: 'cejas bajas',
  browInnerUp: 'cejas levantadas por dentro',
  browOuterUp: 'cejas levantadas por fuera',
  cheekSquint: 'mejillas subidas',
  eyeBlink: 'párpados bajos',
  eyeSquint: 'ojos entornados',
  eyeWide: 'ojos muy abiertos',
  jawOpen: 'boca abierta',
  mouthClose: 'boca cerrada',
  mouthDimple: 'hoyuelos',
  mouthFrown: 'comisuras abajo',
  mouthFunnel: 'labios en embudo',
  mouthLowerDown: 'labio inferior abajo',
  mouthPress: 'labios apretados',
  mouthPucker: 'labios juntos hacia fuera',
  mouthRollLower: 'labio inferior hacia dentro',
  mouthRollUpper: 'labio superior hacia dentro',
  mouthShrugLower: 'barbilla apretada',
  mouthShrugUpper: 'labio superior empujado',
  mouthSmile: 'comisuras arriba',
  mouthStretch: 'boca estirada',
  mouthUpperUp: 'labio superior subido',
  noseSneer: 'nariz arrugada',
}

/** Distances of the face, which say something both when they are large and when they are small. */
const SHAPES: Record<string, [more: string, less: string]> = {
  browGap: ['cejas separadas', 'cejas juntas'],
  cornersUp: ['comisuras arriba', 'comisuras abajo'],
  eyeOpening: ['ojos muy abiertos', 'ojos entornados'],
  innerBrowHeight: ['cejas levantadas por dentro', 'cejas bajas'],
  lipsApart: ['boca abierta', 'boca cerrada'],
  mouthWidth: ['boca estirada', 'boca encogida'],
  outerBrowHeight: ['cejas levantadas por fuera', 'cejas bajas'],
}

const reasonWord = ({ gesture, more }: Reason): string | undefined =>
  SHAPES[gesture]?.[more ? 0 : 1] ?? (more ? GESTURES[gesture] : undefined)

/** The two strongest reasons that can be said in words. */
export function why(because: Reason[]): string[] {
  const words = because.map(reasonWord).filter((word) => word !== undefined)
  return [...new Set(words)].slice(0, 2)
}

export const CAMERA_PROBLEMS: Record<CameraProblem, string> = {
  denied: 'El navegador no tiene permiso para usar la cámara. Actívalo en el candado de la barra de direcciones y vuelve a intentarlo.',
  missing: 'No encuentro ninguna cámara en este dispositivo. Puedes abrir una foto.',
  busy: 'Otro programa está usando la cámara. Ciérralo y vuelve a intentarlo.',
  insecure: 'El navegador solo deja usar la cámara en páginas https o en localhost. Puedes abrir una foto.',
  unknown: 'No he podido abrir la cámara. Vuelve a intentarlo o abre una foto.',
}

export const CAMERA_LOST: Record<CameraLoss, string> = {
  hidden: 'He apagado la cámara al ocultarse la página. Si quieres seguir, vuelve a encenderla.',
  unplugged: 'La cámara se ha desconectado. Conéctala y vuelve a intentarlo, o abre una foto.',
}

export const percent = (share: number): string => `${String(Math.round(share * 100))}\u00a0%`
