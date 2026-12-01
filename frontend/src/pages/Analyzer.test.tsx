import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import Analyzer from './Analyzer'
import type { PredictionResponse } from '../api'

const mocked = vi.hoisted(() => ({ getJson: vi.fn(), predict: vi.fn() }))
vi.mock('../api', () => ({ ...mocked, ApiError: Error }))

const actualShape: PredictionResponse = {
  request_id: 'unit-test', status: 'success', recipe_name: null, processing_time_ms: 13,
  warnings: [],
  results: [{
    model_id: 'tfidf_lr', display_name: 'TF-IDF + LR', status: 'success',
    predicted_class: 'Fast', predicted_class_id: 0, duration_range: '≤30 menit',
    inference_time_ms: 5, initialization_time_ms: null, input_truncated: null, deployment_seed: null,
    probabilities: [{class_id:0, class_name:'Fast', probability: .7},
      {class_id:1, class_name:'Medium', probability: .2}, {class_id:2, class_name:'Slow', probability: .1}],
  }],
}

describe('Analyzer', () => {
  beforeEach(() => {
    mocked.getJson.mockResolvedValue({models:[{model_id:'tfidf_lr', display_name:'TF-IDF + LR', enabled:true, status:'ready'}]})
    mocked.predict.mockResolvedValue(actualShape)
  })
  afterEach(() => { cleanup(); vi.clearAllMocks() })

  it('links empty and whitespace-only errors to visible labels on submit', async () => {
    render(<Analyzer />)
    await screen.findByRole('option', {name:'TF-IDF + LR'})
    fireEvent.change(screen.getByLabelText('Instruksi memasak'), {target:{value:'  \u200b '}})
    fireEvent.click(screen.getByRole('button', {name:'Analisis Resep'}))
    expect(screen.getByLabelText('Bahan makanan').getAttribute('aria-invalid')).toBe('true')
    expect(screen.getByLabelText('Instruksi memasak').getAttribute('aria-describedby')).toBe('instructions-error')
    expect(mocked.predict).not.toHaveBeenCalled()
  })

  it('uses a selected model and shows backend class probabilities', async () => {
    render(<Analyzer />)
    await screen.findByRole('option', {name:'TF-IDF + LR'})
    fireEvent.click(screen.getByRole('button', {name:'Gunakan contoh'}))
    fireEvent.change(screen.getByLabelText('Model penelitian'), {target:{value:'tfidf_lr'}})
    fireEvent.click(screen.getByRole('button', {name:'Analisis Resep'}))
    await screen.findByRole('article', {name:'TF-IDF + LR'})
    expect(mocked.predict).toHaveBeenCalledWith(expect.objectContaining({models:['tfidf_lr']}), expect.any(AbortSignal))
    expect(screen.getByText('70%')).toBeTruthy()
    fireEvent.click(screen.getByRole('button', {name:'Reset'}))
    expect((screen.getByLabelText('Bahan makanan') as HTMLTextAreaElement).value).toBe('')
  })

  it('prevents a second submit while showing loading', async () => {
    let finish: (reply: PredictionResponse) => void = () => {}
    mocked.predict.mockReturnValueOnce(new Promise<PredictionResponse>((resolve) => {finish = resolve}))
    render(<Analyzer />)
    await screen.findByRole('option', {name:'TF-IDF + LR'})
    fireEvent.click(screen.getByRole('button', {name:'Gunakan contoh'}))
    const form = screen.getByRole('form', {name:'Form analisis resep'})
    fireEvent.submit(form)
    fireEvent.submit(form)
    expect(mocked.predict).toHaveBeenCalledTimes(1)
    expect(screen.getByRole('status').textContent).toMatch(/Model sedang disiapkan|Analisis sedang berjalan/)
    await act(async () => finish(actualShape))
  })

  it('keeps successful results visible after partial failure', async () => {
    mocked.predict.mockResolvedValueOnce({...actualShape, status:'partial_success', results:[
      ...actualShape.results, {model_id:'indobert', display_name:'IndoBERT', status:'failed', error_code:'MODEL_NOT_AVAILABLE', message:'Model tidak tersedia.'}
    ]})
    render(<Analyzer />)
    await screen.findByRole('option', {name:'TF-IDF + LR'})
    fireEvent.click(screen.getByRole('button', {name:'Gunakan contoh'}))
    fireEvent.click(screen.getByRole('button', {name:'Analisis Resep'}))
    await waitFor(() => expect(screen.getByRole('alert').textContent).toContain('Model tidak tersedia.'))
    expect(screen.getByRole('article', {name:'TF-IDF + LR'})).toBeTruthy()
  })
})
