import { useEffect, useRef, useState } from 'react'
import type { ReactNode } from 'react'
import { ArrowRight } from 'lucide-react'
import { Link, useLocation, useNavigate, useSearchParams } from 'react-router-dom'
import { Bar, BarChart, CartesianGrid, ErrorBar, ResponsiveContainer, XAxis, YAxis } from 'recharts'
import tokens from '../../../outputs/docs/DESIGN_TOKENS.json'
import { getJson } from '../api'
import { usePageMotion } from '../usePageMotion'
import './research.css'

const sections = [
  ['dataset', 'Dataset'], ['performa', 'Performa model'], ['per-kelas', 'Metrik per kelas'],
  ['matriks', 'Confusion matrix'], ['ablation', 'Ablation input'], ['temporal', 'Ketahanan temporal'],
  ['perubahan', 'Perubahan prediksi'], ['bootstrap', 'Interval bootstrap'],
  ['ordinal', 'Kesalahan ordinal'], ['efisiensi', 'Efisiensi komputasi'],
] as const

const classes = [
  { name: 'Fast', range: '≤30 menit', color: 'var(--fast, #4B647D)' },
  { name: 'Medium', range: '>30 hingga 60 menit', color: 'var(--medium, #76551F)' },
  { name: 'Slow', range: '>60 menit', color: 'var(--slow, #722F37)' },
] as const

const modelTokens = tokens.color.researchModels
const modelSeries = {
  tfidf_lr: modelTokens['tfidf-lr'], bilstm: modelTokens.bilstm, indobert: modelTokens.indobert,
  text_length_lr: modelTokens['text-length-lr'], majority_classifier: modelTokens['majority-classifier'],
}
type ResearchModel = keyof typeof modelSeries
type Model = { model_id: ResearchModel, display_name: string }
type Aggregation = 'three_seed_mean' | 'single_run' | 'mixed' | 'descriptive' | 'paired_group_bootstrap'
type TestSplit = 'held_out_test' | 'validation'
type Scope = 'all' | 'affected' | 'unaffected'
type Scenario = 'E1_ingredient' | 'E2_instruction' | 'E3_combined' | 'E4_robustness' | 'E5_combined_masked' | 'E6_removal'
type Metadata = {
  source: string[], split: TestSplit | 'dataset' | 'benchmark' | null, scope: Scope | null,
  sample_count: number | null, aggregation_method: Aggregation | null,
}
type Envelope<T> = { meta: Metadata, data: T }
type Rows<T> = { rows: T[] }
type ByModel = Model & { scenario: Scenario, aggregation_method: Aggregation }
type SplitRow = { split: 'train' | TestSplit, recipe_count: number, group_count: number, affected_count: number, affected_group_count: number }
type Masking = { regex_version: number, mask_token: string, detected_candidates: number, masked_expressions: number, masked_recipes: number }
type Overview = { dataset_version: string, total_recipes: number, total_groups: number, class_distribution: { class_id: number, class_name: string, count: number }[], splits: SplitRow[], temporal_masking: Masking }
type Performance = ByModel & { seeds: number[], runs: number, metrics: Record<MetricId, number>, std_accuracy: number | null, std_macro_f1: number | null }
type ClassMetric = ByModel & { class_id: number, class_name: string, precision: number, recall: number, f1: number, std_f1: number | null, support: number }
type Matrix = ByModel & { count_kind: 'count' | 'mean_count', cells: { actual_class_id: number, predicted_class_id: number, count: number, proportion: number }[] }
type Comparison = Model & { scenario: Scenario, runs: number, mean_accuracy: number, mean_macro_f1: number, std_macro_f1: number, mean_qwk: number }
type Ablation = Comparison & { mean_balanced_accuracy: number }
type Temporal = Comparison & { scope: Scope, sample_count: number }
type Delta = Model & { scenario: Scenario, scope: Scope, reference_scenario: Scenario, macro_f1_difference: number }
type Flip = Model & { scenario: Scenario, scope: Scope, sample_count: number, mean_flip_rate: number, mean_changed: number, mean_correct_to_wrong: number, mean_wrong_to_correct: number, mean_wrong_to_different_wrong: number }
type Bootstrap = { rq: string, scope: Scope, model_a_id: ResearchModel, scenario_a: Scenario, model_b_id: ResearchModel, scenario_b: Scenario, observed_difference: number, ci_lower: number, ci_upper: number, ci_includes_zero: boolean, recipe_groups: number, missing_class_resamples: number, iterations: number, confidence_level: number }
type Ordinal = Model & { aggregation_method: Aggregation, correct_rate: number, adjacent_error_rate: number, extreme_error_rate: number, ordinal_mae: number, underestimation_rate: number, overestimation_rate: number }
type Efficiency = Model & { seed: number | null, device: string, hardware: string, precision: string | null, batch_size: number, parameters: number | null, parameter_size_mib: number | null, mean_inference_seconds: number, std_inference_seconds: number, milliseconds_per_recipe: number, recipes_per_second: number }

const metricLabels = {
  macro_f1: 'Macro F1', accuracy: 'Akurasi', balanced_accuracy: 'Akurasi berimbang',
  macro_precision: 'Presisi makro', macro_recall: 'Recall makro', weighted_f1: 'F1 tertimbang', qwk: 'QWK',
}
type MetricId = keyof typeof metricLabels
const metricIds = Object.keys(metricLabels) as MetricId[]

const splitLabels = { train: 'Pelatihan', held_out_test: 'Held-out test', validation: 'Validasi', dataset: 'Dataset penuh', benchmark: 'Benchmark riset · validasi' }
const scopeLabels = { all: 'Seluruh split', affected: 'Terdampak', unaffected: 'Tidak terdampak' }
const scenarios: Record<Scenario, string> = {
  E1_ingredient: 'E1 · Bahan', E2_instruction: 'E2 · Instruksi', E3_combined: 'E3 · Gabungan asli',
  E4_robustness: 'E4 · Uji dengan masking', E5_combined_masked: 'E5 · Latih dan uji dengan masking', E6_removal: 'E6 · Uji tanpa ekspresi durasi',
}
const ablationScenarios: Scenario[] = ['E1_ingredient', 'E2_instruction', 'E3_combined']
const temporalScenarios: Scenario[] = ['E3_combined', 'E4_robustness', 'E5_combined_masked', 'E6_removal']
const aggregationLabels = {
  three_seed_mean: 'Rata-rata 3 seed', single_run: 'Satu run', mixed: 'Rata-rata 3 seed dan baseline satu run',
  descriptive: 'Ringkasan deskriptif', paired_group_bootstrap: 'Bootstrap berpasangan per grup resep',
}

const count = new Intl.NumberFormat('id-ID').format
const decimal = new Intl.NumberFormat('id-ID', { maximumFractionDigits: 3 }).format
const meanCount = new Intl.NumberFormat('id-ID', { maximumFractionDigits: 2 }).format
const percent = new Intl.NumberFormat('id-ID', { style: 'percent', maximumFractionDigits: 2 }).format
const signed = new Intl.NumberFormat('id-ID', { maximumFractionDigits: 2, signDisplay: 'exceptZero' }).format
const points = (fraction: number) => signed(fraction * 100)
const deviationPoints = (fraction: number) => meanCount(fraction * 100)
const optional = (value: number | null, format: (number: number) => string = decimal) => value === null ? '—' : format(value)

function Section<T>({ index, path, controls, isEmpty, children }: {
  index: number, path: string, controls?: ReactNode, isEmpty: (data: T) => boolean,
  children: (data: T, meta: Metadata) => ReactNode,
}) {
  const [attempt, retry] = useState(0)
  const [result, setResult] = useState<{ key: string, payload?: Envelope<T> }>()
  const key = `${path}:${attempt}`
  useEffect(() => {
    const controller = new AbortController()
    getJson<Envelope<T>>(`/research/${path}`, controller.signal).then(
      (payload) => { if (!controller.signal.aborted) setResult({ key, payload }) },
      () => { if (!controller.signal.aborted) setResult({ key }) },
    )
    return () => controller.abort()
  }, [path, key])

  const [id, title] = sections[index]
  const payload = result?.key === key ? result.payload : undefined
  return (
    <section className="research-section" aria-labelledby={id}>
      <header className="research-section-heading">
        <span className="research-index" aria-hidden="true">{String.fromCharCode(65 + index)}</span>
        <h2 id={id} tabIndex={-1}>{title}</h2>
      </header>
      {controls}
      {result?.key !== key ? <p className="research-state" role="status">Memuat {title.toLowerCase()}…</p>
        : !payload ? <div className="research-state research-error"><p role="alert">Data {title.toLowerCase()} belum dapat dimuat.</p><button type="button" className="button outline" onClick={() => retry(attempt + 1)}>Coba lagi</button></div>
        : isEmpty(payload.data) ? <p className="research-state" role="status">Data belum tersedia untuk bagian dan cakupan ini.</p>
        : <>
          <Context meta={payload.meta} />
          {children(payload.data, payload.meta)}
          <details className="research-details research-source">
            <summary>Sumber data</summary>
            <ul>{payload.meta.source.map((source) => <li key={source}>{source}</li>)}</ul>
          </details>
        </>}
    </section>
  )
}

function Context({ meta }: { meta: Metadata }) {
  const context = [meta.split && splitLabels[meta.split], meta.scope && scopeLabels[meta.scope],
    meta.sample_count !== null && `${count(meta.sample_count)} resep`,
    meta.aggregation_method && aggregationLabels[meta.aggregation_method]].filter(Boolean)
  return <p className="research-context">{context.join(' · ')}</p>
}

function DataTable({ caption, headings, rows, collapsed = false }: { caption: string, headings: string[], rows: ReactNode[][], collapsed?: boolean }) {
  const table = <div className="research-table-scroll" role="region" aria-label={caption} tabIndex={0}>
    <table className="research-table">
      <caption>{caption}</caption>
      <thead><tr>{headings.map((heading) => <th scope="col" key={heading}>{heading}</th>)}</tr></thead>
      <tbody>{rows.map(([name, ...values], row) => <tr key={row}><th scope="row">{name}</th>{values.map((value, column) => <td key={column}>{value}</td>)}</tr>)}</tbody>
    </table>
  </div>
  return collapsed ? <details className="research-details"><summary>Lihat tabel data <span className="research-visually-hidden">{caption}</span></summary>{table}</details> : table
}

type Series = { id: string, label: string, fill: string, outline?: string }
const series = (ids: ResearchModel[]): Series[] => ids.map((id) => ({ id, ...modelSeries[id] }))
const allModels = Object.keys(modelSeries) as ResearchModel[]
const allSeries = series(allModels)
const neuralSeries = series(['bilstm', 'indobert'])
const chartTicks = [0, 0.25, 0.5, 0.75, 1]

function PercentChart({ title, values, series, stacked = false, withDeviation = false }: {
  title: string, values: { name: string, [key: string]: string | number | undefined }[], series: Series[],
  stacked?: boolean, withDeviation?: boolean,
}) {
  return <figure className="research-figure">
    <figcaption>{title}</figcaption>
    <div className="research-chart" aria-hidden="true">
      <ResponsiveContainer width="100%" height="100%" minWidth={1} minHeight={1} initialDimension={{ width: 280, height: 236 }}>
        <BarChart data={values} margin={{ top: 6, right: 4, left: 0, bottom: 0 }} barGap={2} accessibilityLayer={false}>
          <CartesianGrid stroke="#E4DBD8" vertical={false} />
          <XAxis dataKey="name" tick={{ fill: '#262124', fontSize: 11 }} tickLine={false} axisLine={false} interval={0} />
          <YAxis width={44} domain={[0, 1]} ticks={chartTicks} tickFormatter={percent} tick={{ fill: '#262124', fontSize: 11 }} tickLine={false} axisLine={false} />
          {series.map(({ id, fill, label, outline }) => <Bar key={id} name={label} dataKey={id} fill={fill}
            stroke={outline} strokeWidth={outline ? 1 : undefined} maxBarSize={42} isAnimationActive={false} stackId={stacked ? 'rates' : undefined}>
            {withDeviation && <ErrorBar dataKey={`${id}_deviation`} stroke="#262124" width={3} />}
          </Bar>)}
        </BarChart>
      </ResponsiveContainer>
    </div>
    <ul className="research-legend" aria-label="Legenda grafik">
      {series.map(({ id, fill, label, outline }) => <li key={id}><span aria-hidden="true" style={{ backgroundColor: fill, borderColor: outline ?? fill }} />{label}</li>)}
    </ul>
  </figure>
}

function datasetView(data: Overview) {
  const { temporal_masking: masking } = data
  return <>
    <dl className="research-facts">
      <div><dt>Resep</dt><dd>{count(data.total_recipes)}</dd></div>
      <div><dt>Grup resep</dt><dd>{count(data.total_groups)}</dd></div>
      <div><dt>Resep terdampak masking</dt><dd>{count(masking.masked_recipes)}</dd></div>
    </dl>
    <h3>Distribusi kategori</h3>
    <ul className="research-distribution">
      {data.class_distribution.map(({ class_id, class_name, count: recipes }) => <li key={class_id}>
        <div><strong>{class_name}</strong><span>{classes[class_id].range}</span><b>{count(recipes)} resep</b></div>
        <div className="research-track" aria-hidden="true"><span style={{ width: `${recipes / data.total_recipes * 100}%`, backgroundColor: classes[class_id].color }} /></div>
      </li>)}
    </ul>
    <p>Dataset versi {data.dataset_version}. Masking menandai {count(masking.masked_expressions)} dari {count(masking.detected_candidates)} kandidat ekspresi durasi.</p>
    <DataTable caption="Pembagian dataset berdasarkan grup" headings={['Split', 'Resep', 'Grup resep', 'Resep terdampak', 'Grup terdampak']}
      rows={data.splits.map((row) => [splitLabels[row.split], count(row.recipe_count), count(row.group_count), count(row.affected_count), count(row.affected_group_count)])} />
  </>
}

function performanceView({ rows }: Rows<Performance>) {
  const leading = rows.reduce((best, row) => row.metrics.macro_f1 > best.metrics.macro_f1 ? row : best)
  return <>
    <p><strong>{leading.display_name}</strong> mencatat Macro F1 E3 tertinggi secara deskriptif ({percent(leading.metrics.macro_f1)}). Interval bootstrap memberi konteks untuk membaca selisih antarmodel.</p>
    <DataTable caption="Hasil E3 pada held-out test" headings={['Model', ...metricIds.map((id) => metricLabels[id] + (id === 'qwk' ? '' : ' (%)')), 'SD Macro F1 (pp)', 'SD akurasi (pp)', 'Agregasi']}
      rows={rows.map((row) => [row.display_name, ...metricIds.map((id) => id === 'qwk' ? decimal(row.metrics[id]) : percent(row.metrics[id])),
        optional(row.std_macro_f1, deviationPoints), optional(row.std_accuracy, deviationPoints), row.seeds.length ? `Rata-rata seed ${row.seeds.join(', ')}` : aggregationLabels[row.aggregation_method]])} />
    <p className="research-note">SD = simpangan baku. pp = poin persentase. QWK dinyatakan sebagai koefisien.</p>
  </>
}

function classView({ rows }: Rows<ClassMetric>) {
  const values = classes.map(({ name }, id) => ({ name, ...Object.fromEntries(rows.filter((row) => row.class_id === id).map((row) => [row.model_id, row.f1])) }))
  return <>
    <PercentChart title="F1 per kelas · E3 (%)" values={values} series={allSeries} />
    <DataTable collapsed caption="Metrik per kelas pada E3" headings={['Model', 'Kelas', 'Presisi (%)', 'Recall (%)', 'F1 (%)', 'SD F1 (pp)', 'Dukungan (resep)', 'Agregasi']}
      rows={rows.map((row) => [row.display_name, row.class_name, percent(row.precision), percent(row.recall), percent(row.f1), optional(row.std_f1, deviationPoints), count(row.support), aggregationLabels[row.aggregation_method]])} />
  </>
}

function matrixView({ matrices }: { matrices: Matrix[] }, selected: string | null, setSelected: (model: string) => void) {
  const matrix = matrices.find(({ model_id }) => model_id === selected) ?? matrices[0]
  const colors = tokens.color.confusionMatrix
  return <>
    <Filter label="Model matriks" name="matrix-model" value={matrix.model_id} onChange={setSelected} options={matrices.map((item) => [item.model_id, item.display_name])} />
    <p className="research-note">Baris menunjukkan kelas aktual. Kolom menunjukkan kelas prediksi. Persentase dihitung dalam setiap kelas aktual.</p>
    <table className="research-table research-matrix">
      <caption>{matrix.display_name} · E3 · {matrix.count_kind === 'mean_count' ? 'Rata-rata jumlah resep dari 3 seed' : 'Jumlah resep'}</caption>
      <thead><tr><th scope="col">Aktual / prediksi</th>{classes.map(({ name }) => <th scope="col" key={name}>{name}</th>)}</tr></thead>
      <tbody>{classes.map(({ name }, actual) => <tr key={name}>
        <th scope="row">{name}</th>
        {classes.map(({ name: prediction }, predicted) => {
          const cell = matrix.cells.find((item) => item.actual_class_id === actual && item.predicted_class_id === predicted)
          if (!cell) return <td key={prediction}>—</td>
          const color = cell.proportion >= 0.67 ? colors.high : cell.proportion >= 0.33 ? colors.mid : colors.low
          return <td key={prediction} style={{ backgroundColor: color.fill, color: color.ink }}><strong>{meanCount(cell.count)}</strong><small>{percent(cell.proportion)}</small></td>
        })}
      </tr>)}</tbody>
    </table>
  </>
}

function Filter({ label, name, value, options, onChange }: {
  label: string, name: string, value: string, options: ReadonlyArray<readonly [string, string]>, onChange: (value: string) => void,
}) {
  return <div className="research-filter">
    <label htmlFor={name}>{label}</label>
    <select id={name} name={name} value={value} onChange={(event) => onChange(event.currentTarget.value)}>
      {options.map(([id, title]) => <option key={id} value={id}>{title}</option>)}
    </select>
  </div>
}

function scenarioChart(rows: Comparison[], scenarioIds: Scenario[], title: string) {
  const data = scenarioIds.map((scenario) => {
    const values = rows.filter((row) => row.scenario === scenario)
    return { name: scenario.slice(0, 2), ...Object.fromEntries(values.flatMap((row) => [
      [row.model_id, row.mean_macro_f1], [`${row.model_id}_deviation`, row.std_macro_f1],
    ])) }
  })
  return <>
    <PercentChart title={title} values={data} series={neuralSeries} withDeviation />
    <p className="research-note">Garis pada batang menunjukkan ±1 simpangan baku dari tiga seed.</p>
    <ul className="research-scenarios" aria-label="Skenario grafik">{scenarioIds.map((id) => <li key={id}>{scenarios[id]}</li>)}</ul>
  </>
}

function ablationView({ rows }: Rows<Ablation>) {
  return <>
    {scenarioChart(rows, ablationScenarios, 'Rata-rata Macro F1 menurut input (%)')}
    <DataTable collapsed caption="Metrik menurut input" headings={['Model', 'Skenario', 'Macro F1 (%)', 'SD Macro F1 (pp)', 'Akurasi (%)', 'Akurasi berimbang (%)', 'QWK', 'Run']}
      rows={rows.map((row) => [row.display_name, scenarios[row.scenario], percent(row.mean_macro_f1), deviationPoints(row.std_macro_f1), percent(row.mean_accuracy), percent(row.mean_balanced_accuracy), decimal(row.mean_qwk), count(row.runs)])} />
  </>
}

function temporalView({ rows, deltas }: { rows: Temporal[], deltas: Delta[] }, meta: Metadata) {
  return <>
    <p>Subset terdampak berisi resep dengan ekspresi durasi yang ditandai untuk masking.</p>
    {scenarioChart(rows, temporalScenarios, 'Rata-rata Macro F1 menurut perlakuan (%)')}
    <DataTable collapsed caption="Metrik ketahanan temporal" headings={['Model', 'Skenario', 'Resep', 'Macro F1 (%)', 'SD Macro F1 (pp)', 'Akurasi (%)', 'QWK', 'Run']}
      rows={rows.map((row) => [row.display_name, scenarios[row.scenario], count(row.sample_count), percent(row.mean_macro_f1), deviationPoints(row.std_macro_f1), percent(row.mean_accuracy), decimal(row.mean_qwk), count(row.runs)])} />
    {deltas.length > 0 ? <DataTable collapsed caption="Selisih Macro F1 dari E3" headings={['Model', 'Skenario', 'Skenario acuan', 'Selisih (pp)']}
      rows={deltas.map((row) => [row.display_name, scenarios[row.scenario], scenarios[row.reference_scenario], points(row.macro_f1_difference)])} />
      : meta.split === 'validation' && <p className="research-note">Ringkasan validasi menyediakan metrik tiap skenario. Selisih terhadap E3 tersedia pada held-out test.</p>}
  </>
}

function flipView({ rows }: Rows<Flip>) {
  const scenarioIds: Scenario[] = ['E4_robustness', 'E6_removal']
  const values = scenarioIds.map((scenario) => ({ name: `${scenario.slice(0, 2)} vs E3`, ...Object.fromEntries(rows.filter((row) => row.scenario === scenario).map((row) => [row.model_id, row.mean_flip_rate])) }))
  return <>
    <p>Perubahan kategori dihitung terhadap prediksi E3 pada resep yang sama, termasuk perubahan antar kategori yang sama-sama keliru.</p>
    <PercentChart title="Rata-rata resep dengan prediksi berubah (%)" values={values} series={neuralSeries} />
    <ul className="research-scenarios" aria-label="Skenario grafik">{scenarioIds.map((id) => <li key={id}>{scenarios[id]}</li>)}</ul>
    <DataTable collapsed caption="Rincian perubahan prediksi, rata-rata jumlah resep" headings={['Model', 'Skenario', 'Resep', 'Berubah (%)', 'Berubah (resep)', 'Benar → salah', 'Salah → benar', 'Salah → salah lain']}
      rows={rows.map((row) => [row.display_name, scenarios[row.scenario], count(row.sample_count), percent(row.mean_flip_rate), meanCount(row.mean_changed), meanCount(row.mean_correct_to_wrong), meanCount(row.mean_wrong_to_correct), meanCount(row.mean_wrong_to_different_wrong)])} />
  </>
}

function bootstrapView({ rows }: Rows<Bootstrap>) {
  const span = Math.ceil(Math.max(...rows.flatMap((row) => [Math.abs(row.ci_lower), Math.abs(row.ci_upper), Math.abs(row.observed_difference)])) * 20) / 20 || 0.05
  const x = (value: number) => `${(value + span) / (2 * span) * 100}%`
  const confidence = percent(rows[0].confidence_level)
  const comparison = (row: Bootstrap) => `${modelSeries[row.model_a_id].label} ${row.scenario_a.slice(0, 2)} − ${modelSeries[row.model_b_id].label} ${row.scenario_b.slice(0, 2)}`
  const includingZero = rows.filter((row) => row.ci_includes_zero).length
  return <>
    <p><strong>{count(includingZero)} dari {count(rows.length)} interval {confidence} mencakup nol.</strong> Ketidakpastian ini membatasi kesimpulan tentang keunggulan statistik dan kesetaraan.</p>
    <figure className="research-figure">
      <figcaption>Selisih Macro F1 (A − B) dan interval kepercayaan {confidence} · poin persentase</figcaption>
      <div className="research-forest" aria-hidden="true">
        {rows.map((row) => <div className="research-forest-row" key={`${row.rq} ${row.scope} ${comparison(row)}`}>
          <div><small>{row.rq} · {scopeLabels[row.scope]}</small><span>{comparison(row)}</span></div>
          <div className="research-interval">
            <span className="research-whisker" style={{ left: x(row.ci_lower), width: `${(row.ci_upper - row.ci_lower) / (2 * span) * 100}%` }} />
            <i style={{ left: x(row.observed_difference) }} />
          </div>
        </div>)}
        <div className="research-forest-row"><span /><div className="research-interval-axis"><span>{points(-span)}</span><span>0</span><span>{points(span)}</span></div></div>
      </div>
      <p className="research-note">Titik menunjukkan estimasi. Garis mendatar menunjukkan interval. Garis putus-putus menandai selisih nol.</p>
    </figure>
    <DataTable collapsed caption="Perbandingan bootstrap berpasangan per grup resep" headings={['Perbandingan A − B', 'Pertanyaan', 'Cakupan', 'Selisih (pp)', 'Batas bawah (pp)', 'Batas atas (pp)', 'Memuat nol', 'Grup resep', 'Resampel dengan kelas absen', 'Iterasi']}
      rows={rows.map((row) => [comparison(row), row.rq, scopeLabels[row.scope], points(row.observed_difference), points(row.ci_lower), points(row.ci_upper), row.ci_includes_zero ? 'Ya' : 'Tidak', count(row.recipe_groups), count(row.missing_class_resamples), count(row.iterations)])} />
  </>
}

const ordinalSeries = [
  { id: 'correct_rate', label: 'Tepat', fill: '#52749C' },
  { id: 'adjacent_error_rate', label: 'Meleset 1 kelas', fill: '#B9975B', outline: '#59401D' },
  { id: 'extreme_error_rate', label: 'Meleset 2 kelas', fill: '#722F37' },
]
const modelAxis: Record<ResearchModel, string> = { tfidf_lr: 'TF-IDF', bilstm: 'BiLSTM', indobert: 'IndoBERT', text_length_lr: 'Panjang', majority_classifier: 'Mayoritas' }

function ordinalView({ rows }: Rows<Ordinal>) {
  const values = rows.map((row) => ({ name: modelAxis[row.model_id], correct_rate: row.correct_rate, adjacent_error_rate: row.adjacent_error_rate, extreme_error_rate: row.extreme_error_rate }))
  return <>
    <PercentChart title="Distribusi jarak kesalahan · E3 (%)" values={values} series={ordinalSeries} stacked />
    <p className="research-note">Panjang merujuk pada Text Length + LR. Mayoritas merujuk pada Majority Classifier. Ordinal MAE mengukur rata-rata jarak absolut dalam langkah kelas.</p>
    <DataTable collapsed caption="Kesalahan ordinal dan arah kesalahan" headings={['Model', 'Tepat (%)', 'Meleset 1 kelas (%)', 'Meleset 2 kelas (%)', 'MAE (langkah kelas)', 'Terlalu rendah (%)', 'Terlalu tinggi (%)', 'Agregasi']}
      rows={rows.map((row) => [row.display_name, percent(row.correct_rate), percent(row.adjacent_error_rate), percent(row.extreme_error_rate), decimal(row.ordinal_mae), percent(row.underestimation_rate), percent(row.overestimation_rate), aggregationLabels[row.aggregation_method]])} />
  </>
}

function efficiencyView({ rows }: Rows<Efficiency>) {
  const hardwareGroups = new Map<string, Efficiency[]>()
  for (const row of rows) {
    const hardware = `${row.device} · ${row.hardware}`
    hardwareGroups.set(hardware, [...(hardwareGroups.get(hardware) ?? []), row])
  }
  return <>
    <p>Benchmark menggunakan resep validasi. Waktu inferensi ini mengikuti perangkat dan konfigurasi eksperimen. BiLSTM dan IndoBERT diukur pada seed yang tercantum di tabel.</p>
    {Array.from(hardwareGroups, ([hardware, models]) => <DataTable key={hardware} caption={hardware} headings={['Model', 'Seed', 'Presisi', 'Ukuran batch (resep)', 'Parameter', 'Ukuran parameter (MiB)', 'Rata-rata (detik)', 'SD (detik)', 'ms/resep', 'Resep/detik']}
      rows={models.map((row) => [row.display_name, optional(row.seed, count), row.precision ?? '—', count(row.batch_size), optional(row.parameters, count), optional(row.parameter_size_mib), decimal(row.mean_inference_seconds), decimal(row.std_inference_seconds), decimal(row.milliseconds_per_recipe), decimal(row.recipes_per_second)])} />)}
    <p className="research-note">— menandai nilai yang tidak tercatat. Bandingkan latensi dengan mempertimbangkan perangkat, ukuran batch, dan presisi.</p>
  </>
}

const splitOptions = [['held_out_test', splitLabels.held_out_test], ['validation', splitLabels.validation]] as const
const scopeOptions = [['all', scopeLabels.all], ['affected', scopeLabels.affected], ['unaffected', scopeLabels.unaffected]] as const
const noRows = (data: Rows<unknown>) => data.rows.length === 0

export default function Research() {
  const [search] = useSearchParams()
  const { hash } = useLocation()
  const navigate = useNavigate()
  const ablationSplit = search.get('ablation-split') === 'validation' ? 'validation' : 'held_out_test'
  const temporalSplit = search.get('temporal-split') === 'validation' ? 'validation' : 'held_out_test'
  const allowedTemporalScopes = temporalSplit === 'validation' ? scopeOptions.slice(0, 2) : scopeOptions
  const temporalScope = allowedTemporalScopes.find(([id]) => id === search.get('temporal-scope'))?.[0] ?? 'all'
  const flipScope = search.get('flip-scope') === 'unaffected' ? 'unaffected' : 'affected'

  useEffect(() => {
    const target = sections.find(([id]) => hash === `#${id}`)?.[0]
    if (target) document.getElementById(target)?.scrollIntoView()
  }, [hash])

  function updateFilter(name: string, value: string) {
    const next = new URLSearchParams(search)
    next.set(name, value)
    if (name === 'temporal-split' && value === 'validation' && temporalScope === 'unaffected') next.set('temporal-scope', 'all')
    void navigate({ search: next.toString(), hash }, { replace: true, preventScrollReset: true })
  }

  const pageRef = useRef<HTMLDivElement>(null)
  usePageMotion(pageRef, '.research-intro, .research-toc', '.research-section')

  return <div ref={pageRef} className="container research-page">
    <header className="research-intro">
      <div>
        <h1>Hasil Penelitian</h1>
        <p>Evaluasi klasifikasi kategori durasi resep Indonesia. Hasil utama berasal dari held-out test pada skenario E3, yang menggabungkan bahan dan instruksi.</p>
      </div>
      <Link className="button outline" to="/methodology">Baca Metodologi <ArrowRight aria-hidden="true" size={17} /></Link>
    </header>
    <div className="research-layout">
      <nav className="research-toc" aria-label="Bagian hasil penelitian">
        <p>Bagian penelitian</p>
        <ol>{sections.map(([id, title]) => <li key={id}><a href={`#${id}`} aria-current={hash === `#${id}` ? 'location' : undefined}>{title}</a></li>)}</ol>
      </nav>
      <div className="research-panels">
        <Section<Overview> index={0} path="overview" isEmpty={(data) => !data.total_recipes}>{datasetView}</Section>
        <Section<Rows<Performance>> index={1} path="performance" isEmpty={noRows}>{performanceView}</Section>
        <Section<Rows<ClassMetric>> index={2} path="per-class" isEmpty={noRows}>{classView}</Section>
        <Section<{ matrices: Matrix[] }> index={3} path="confusion-matrices" isEmpty={(data) => !data.matrices.length}>
          {(data) => matrixView(data, search.get('matrix-model'), (value) => updateFilter('matrix-model', value))}
        </Section>
        <Section<Rows<Ablation>> index={4} path={`ablation?split=${ablationSplit}`} isEmpty={noRows}
          controls={<Filter label="Split ablation" name="ablation-split" value={ablationSplit} options={splitOptions} onChange={(value) => updateFilter('ablation-split', value)} />}>{ablationView}</Section>
        <Section<{ rows: Temporal[], deltas: Delta[] }> index={5} path={`temporal?split=${temporalSplit}&scope=${temporalScope}`} isEmpty={noRows}
          controls={<div className="research-filters">
            <Filter label="Split ketahanan temporal" name="temporal-split" value={temporalSplit} options={splitOptions} onChange={(value) => updateFilter('temporal-split', value)} />
            <Filter label="Cakupan resep" name="temporal-scope" value={temporalScope} options={allowedTemporalScopes} onChange={(value) => updateFilter('temporal-scope', value)} />
          </div>}>{temporalView}</Section>
        <Section<Rows<Flip>> index={6} path={`prediction-flips?scope=${flipScope}`} isEmpty={noRows}
          controls={<Filter label="Cakupan perubahan prediksi" name="flip-scope" value={flipScope} options={scopeOptions.slice(1)} onChange={(value) => updateFilter('flip-scope', value)} />}>{flipView}</Section>
        <Section<Rows<Bootstrap>> index={7} path="bootstrap" isEmpty={noRows}>{bootstrapView}</Section>
        <Section<Rows<Ordinal>> index={8} path="ordinal-errors" isEmpty={noRows}>{ordinalView}</Section>
        <Section<Rows<Efficiency>> index={9} path="efficiency" isEmpty={noRows}>{efficiencyView}</Section>
        <p className="research-endnote">Klasifikasi menggunakan kategori durasi pada metadata resep. Lihat <Link to="/methodology#keterbatasan">keterbatasan penelitian</Link> sebelum menafsirkan hasil.</p>
      </div>
    </div>
  </div>
}
