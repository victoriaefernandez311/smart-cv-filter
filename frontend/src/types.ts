export type Clasificacion = 'cumple' | 'cumple_parcial' | 'no_cumple' | 'error'

export interface DatosCandidato {
  nombre: string | null
  email: string | null
  telefono: string | null
  ubicacion: string | null
  idiomas: string[]
}

/** Esquema de evaluación que devuelve la IA por cada CV. */
export interface EvaluacionIA {
  clasificacion: Exclude<Clasificacion, 'error'>
  resumen: string
  motivos: string[]
  alertas: string[]
  datos: DatosCandidato
}

export interface Vacante {
  nombre: string
  descripcion: string
  keywords_obligatorias: string[]
}

export interface ResultadoCandidato {
  archivo: string
  nombre: string | null
  email: string | null
  telefono: string | null
  clasificacion: Clasificacion
  estado_keywords: string
  keywords_encontradas: string[]
  keywords_faltantes: string[]
  resumen: string
  motivos: string[]
  alertas: string[]
  idiomas_detectados: string[]
  texto_extraido: boolean
  error: string | null
}

export interface EstadoProceso {
  proceso_id: string
  estado: 'pendiente' | 'procesando' | 'completado' | 'cancelado' | 'error'
  total: number
  procesados: number
  archivo_actual: string | null
  mensaje: string | null
}

export interface Proceso {
  id: string
  vacante: Vacante
  estado: EstadoProceso['estado']
  total: number
  procesados: number
  creado_en: string
  resultados: ResultadoCandidato[]
}
