export type ModelId = 'tfidf_lr' | 'bilstm' | 'indobert'
export type ClassName = 'Fast' | 'Medium' | 'Slow'

export interface ModelMetadata {
  model_id: ModelId
  display_name: string
  architecture: string
  status: 'not_loaded' | 'loading' | 'ready' | 'failed'
  enabled: boolean
  parameters: number | null
  deployment_seed: number | null
  max_sequence_length: number | null
  device: string
}

export interface RecipeInput {
  recipe_name: string
  ingredients: string
  instructions: string
}

export interface PredictionRequest extends Omit<RecipeInput, 'recipe_name'> {
  recipe_name: string | null
  models: ModelId[]
}

export interface ClassProbability {
  class_id: 0 | 1 | 2
  class_name: ClassName
  probability: number
}

export interface SuccessfulModelResult {
  model_id: ModelId
  display_name: string
  status: 'success'
  predicted_class_id: 0 | 1 | 2
  predicted_class: ClassName
  duration_range: string
  probabilities: ClassProbability[]
  inference_time_ms: number
  initialization_time_ms: number | null
  input_truncated: boolean | null
  deployment_seed: number | null
}

export interface FailedModelResult {
  model_id: ModelId
  display_name: string
  status: 'failed'
  error_code: string
  message: string
}

export interface PredictionResponse {
  request_id: string
  recipe_name: string | null
  status: 'success' | 'partial_success'
  results: (SuccessfulModelResult | FailedModelResult)[]
  warnings: {code: string, message: string}[]
  processing_time_ms: number
}

type ErrorEnvelope = {error?: {code: string, message: string, details: {field: string | null, reason: string}[]}}

export class ApiError extends Error {
  constructor(message: string, readonly status: number, readonly details: NonNullable<ErrorEnvelope['error']>['details'] = []) {
    super(message)
  }
}

const baseUrl = (import.meta.env.VITE_API_BASE_URL || '/api/v1').replace(/\/$/, '')

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  let response: Response
  try {
    response = await fetch(baseUrl + path, init)
  } catch (error) {
    if (init.signal?.aborted) throw error
    throw new ApiError('Layanan belum dapat dihubungi. Silakan coba lagi.', 0)
  }
  const payload = await response.json().catch(() => null)
  if (!response.ok) {
    const error = (payload as ErrorEnvelope | null)?.error
    throw new ApiError(error?.message || 'Layanan belum dapat menyelesaikan permintaan.', response.status, error?.details)
  }
  if (payload === null) throw new ApiError('Respons layanan tidak dapat dibaca.', response.status)
  return payload as T
}

export function getJson<T>(path: string, signal?: AbortSignal): Promise<T> {
  return request<T>(path, { signal })
}

export function predict(input: PredictionRequest, signal?: AbortSignal) {
  return request<PredictionResponse>('/predict', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(input),
    signal,
  })
}
