import { useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { Activity, FlaskConical, RotateCcw } from 'lucide-react'
import { motion, useReducedMotion } from 'motion/react'
import { ApiError, getJson, predict } from '../api'
import type { ModelId, ModelMetadata, PredictionResponse, RecipeInput, SuccessfulModelResult } from '../api'

const empty: RecipeInput = { recipe_name: '', ingredients: '', instructions: '' }
const example: RecipeInput = {
  recipe_name: 'Telur dadar daun bawang',
  ingredients: '2 telur, daun bawang, bawang merah, cabai, garam, minyak',
  instructions: 'Iris daun bawang, bawang merah, dan cabai. Kocok telur bersama bahan dan garam. Panaskan sedikit minyak, lalu masak telur selama 5 menit sambil membaliknya sekali.',
}
const labels = { recipe_name: 'Nama resep (opsional)', ingredients: 'Bahan makanan', instructions: 'Instruksi memasak' }
const caps = { recipe_name: 120, ingredients: 12000, instructions: 24000 }
const modelIds: ModelId[] = ['tfidf_lr', 'bilstm', 'indobert']
const percent = new Intl.NumberFormat('id-ID', { style: 'percent', maximumFractionDigits: 2 })
const millis = new Intl.NumberFormat('id-ID', { maximumFractionDigits: 2 })
type Errors = Partial<Record<keyof RecipeInput, string>>

function validate(value: RecipeInput): Errors {
  const issues: Errors = {}
  for (const key of Object.keys(value) as (keyof RecipeInput)[]) {
    const cleaned = value[key].normalize('NFKC').replace(/[\u200B-\u200D\uFEFF]/g, '').trim()
    if (key !== 'recipe_name' && !cleaned) issues[key] = labels[key] + ' wajib diisi.'
    if ([...value[key]].length > caps[key]) issues[key] = 'Gunakan maksimal ' + caps[key].toLocaleString('id-ID') + ' karakter.'
  }
  return issues
}

function Result({ result }: { result: SuccessfulModelResult }) {
  const category = result.predicted_class.toLowerCase()
  const reduceMotion = useReducedMotion()
  return <motion.article
    className="result-row"
    aria-label={result.display_name}
    initial={reduceMotion ? false : { y: 12 }}
    animate={{ y: 0 }}
    transition={{ duration: 0.3, ease: 'easeOut' }}
  >
    <div className="result-top">
      <div><h3>{result.display_name}</h3><p>{result.deployment_seed === null ? 'Model baseline' : 'Checkpoint seed ' + result.deployment_seed}</p></div>
      <span className={'class-tag ' + category}>{result.predicted_class} · {result.duration_range}</span>
    </div>
    <ul className="probabilities" aria-label="Probabilitas kelas">
      {result.probabilities.map(({class_id, class_name, probability}) => <li key={class_id} className={class_name.toLowerCase()}>
        <div><span>{class_name}</span><strong>{percent.format(probability)}</strong></div>
        <progress value={probability} max={1} aria-label={'Probabilitas ' + class_name} />
      </li>)}
    </ul>
    <p className="result-meta">Inferensi CPU {millis.format(result.inference_time_ms)} ms
      {result.initialization_time_ms !== null && <> · Inisialisasi {millis.format(result.initialization_time_ms)} ms</>}
    </p>
    {result.input_truncated && <p className="inline-note">Teks dipotong sesuai batas token model.</p>}
  </motion.article>
}

export default function Analyzer() {
  const [form, setForm] = useState(empty)
  const [selection, setSelection] = useState<ModelId | 'all'>('all')
  const [metadata, setMetadata] = useState<ModelMetadata[]>([])
  const [metadataError, setMetadataError] = useState(false)
  const [errors, setErrors] = useState<Errors>({})
  const [failure, setFailure] = useState('')
  const [result, setResult] = useState<PredictionResponse>()
  const [busy, setBusy] = useState(false)
  const current = useRef<AbortController | null>(null)

  const readModels = (signal: AbortSignal) => getJson<{models: ModelMetadata[]}>('/models', signal)
    .then((response) => { if (!signal.aborted) {setMetadata(response.models); setMetadataError(false)} })
    .catch(() => { if (!signal.aborted) setMetadataError(true) })

  useEffect(() => {
    const metadataRequest = new AbortController()
    void readModels(metadataRequest.signal)
    return () => {metadataRequest.abort(); current.current?.abort()}
  }, [])

  async function analyze(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (current.current) return
    const issues = validate(form)
    setErrors(issues)
    setFailure('')
    const first = Object.keys(issues)[0]
    if (first) {
      document.getElementById(first)?.focus()
      return
    }
    const controller = new AbortController()
    current.current = controller
    setBusy(true)
    setResult(undefined)
    try {
      const response = await predict({
        ...form, recipe_name: form.recipe_name.trim() || null,
        models: selection === 'all' ? modelIds : [selection],
      }, controller.signal)
      if (!controller.signal.aborted) {
        setResult(response)
        void readModels(controller.signal)
      }
    } catch (error) {
      if (!controller.signal.aborted) {
        setFailure(error instanceof ApiError ? error.message : 'Analisis gagal. Silakan coba lagi.')
      }
    } finally {
      if (current.current === controller) {
        current.current = null
        if (!controller.signal.aborted) setBusy(false)
      }
    }
  }

  function replaceForm(value: RecipeInput) {
    setForm(value)
    setResult(undefined)
    setErrors({})
    setFailure('')
    setSelection('all')
  }

  const selectedIds = selection === 'all' ? modelIds : [selection]
  const needsWarmup = metadata.length === 0 || selectedIds.some((id) => metadata.find((m) => m.model_id === id)?.status !== 'ready')

  return <div className="container analyzer-page">
    <header className="page-intro"><p className="eyebrow">Alat analisis</p><h1>Analisis Resep</h1>
      <p className="lede">Masukkan bahan dan instruksi untuk melihat kategori durasi dari model penelitian.</p>
    </header>
    <div className="analyzer-grid">
      <form className="recipe-form" noValidate onSubmit={analyze} aria-label="Form analisis resep">
        <div className="form-heading"><h2>Rincian resep</h2><button type="button" className="button text-button" disabled={busy} onClick={() => replaceForm(example)}><FlaskConical size={16} aria-hidden="true" /> Gunakan contoh</button></div>
        {(Object.keys(labels) as (keyof RecipeInput)[]).map((key) => {
          const props = {
            id: key, name: key, value: form[key], required: key !== 'recipe_name',
            'aria-invalid': Boolean(errors[key]), 'aria-describedby': errors[key] ? key + '-error' : undefined,
            onChange: (event: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
              const changed = event.target.value
              setForm((previous) => ({...previous, [key]: changed}))
              if (errors[key]) setErrors((previous) => ({...previous, [key]: undefined}))
            },
          }
          return <div className="field" key={key}>
            <label htmlFor={key}>{labels[key]}</label>
            {key === 'recipe_name' ? <input {...props} placeholder="Misalnya, telur dadar" /> :
              <textarea {...props} rows={key === 'ingredients' ? 4 : 6}
                placeholder={key === 'ingredients' ? 'Tulis bahan yang digunakan…' : 'Tulis langkah memasak…'} />}
            {errors[key] && <p className="field-error" id={key + '-error'} role="alert">{errors[key]}</p>}
          </div>
        })}
        <div className="field">
          <label htmlFor="model">Model penelitian</label>
          <select id="model" value={selection} onChange={(event) => setSelection(event.target.value as typeof selection)}>
            <option value="all">Bandingkan semua model</option>
            {metadata.map((model) => <option key={model.model_id} value={model.model_id}
              disabled={!model.enabled || model.status === 'failed'}>{model.display_name}
              {!model.enabled || model.status === 'failed' ? ' (tidak tersedia)' : model.status === 'loading' ? ' (sedang dimuat)' : ''}</option>)}
          </select>
          {metadataError && <p className="muted">Status model belum dapat diperiksa.</p>}
        </div>
        <div className="actions form-actions">
          <button className="button primary" type="submit" disabled={busy}>{busy ? 'Menganalisis…' : 'Analisis Resep'}</button>
          <button className="button outline" disabled={busy} type="button" onClick={() => replaceForm(empty)}><RotateCcw size={16} aria-hidden="true" /> Reset</button>
        </div>
      </form>
      <section className="results-panel" aria-labelledby="results-heading">
        <div className="form-heading"><h2 id="results-heading">Hasil analisis</h2><Activity size={20} aria-hidden="true" /></div>
        {busy && <p className="empty-result" role="status">{needsWarmup ? 'Model sedang disiapkan. Analisis pertama dapat membutuhkan waktu lebih lama.' : 'Analisis sedang berjalan…'}</p>}
        {failure && <p className="inline-error" role="alert">{failure} Periksa isian atau tekan Analisis Resep untuk mencoba lagi.</p>}
        {!busy && !failure && !result && <div className="empty-result"><p>Hasil akan tampil di sini setelah resep dianalisis.</p></div>}
        {result && <>
          <p className="muted" role="status">{result.status === 'partial_success' ? 'Sebagian hasil model tersedia.' : 'Analisis selesai.'}{result.recipe_name ? ' ' + result.recipe_name : ''}</p>
          {result.warnings.some((warning) => warning.code === 'MODEL_DISAGREEMENT') && <p className="inline-note">Kategori prediksi berbeda. Setiap model mempelajari teks resep dengan pendekatan berbeda.</p>}
          {result.results.map((model) => model.status === 'success' ? <Result key={model.model_id} result={model} /> :
            <div className="inline-error" key={model.model_id} role="alert"><strong>{model.display_name}</strong><p>{model.message}</p></div>)}
          <p className="muted">Total pemrosesan {millis.format(result.processing_time_ms)} ms.</p>
        </>}
        <p className="limitation">Prediksi memperkirakan kategori durasi dari metadata resep. Waktu memasak aktual dapat berbeda.</p>
      </section>
    </div>
  </div>
}
