import { useEffect, useRef, useState } from 'react'
import { ArrowRight } from 'lucide-react'
import { Link, useLocation } from 'react-router-dom'
import { getJson } from '../api'
import { usePageMotion } from '../usePageMotion'
import './research.css'

const contents = [
  ['latar-belakang', 'Latar belakang dan pertanyaan riset'],
  ['dataset-dan-split', 'Dataset dan pembagian grup'],
  ['preprocessing', 'Preprocessing'],
  ['eksperimen', 'Skenario dan arsitektur model'],
  ['metrik', 'Metrik evaluasi'],
  ['masking', 'Masking temporal'],
  ['paired-bootstrap', 'Bootstrap berpasangan'],
  ['keterbatasan', 'Keterbatasan'],
  ['referensi', 'Referensi'],
] as const

type MethodologyData = {
  summary: string
  research_questions: { id: string, question: string }[]
  dataset: {
    dataset_version: string, total_recipes: number, total_groups: number,
    class_distribution: { class_name: string, count: number, class_id: number }[],
    splits: { split: 'train' | 'validation' | 'held_out_test', recipe_count: number, group_count: number }[],
    split_method: string, grouping_method: string, split_seed: number,
    temporal_masking: {
      regex_version: number, mask_token: string, detected_candidates: number, masked_expressions: number,
      masked_recipes: number, independent_validation: boolean,
    },
  }
  preprocessing: string[]
  models: { model_id: string, display_name: string, architecture: string, deployment_seed: number | null, parameters: number | null, max_sequence_length: number | null }[]
  scenarios: { id: string, description: string, input_field: string }[]
  evaluation_metrics: { primary: string, additional: string[], experiment_seeds: number[] }
  bootstrap: { method: string, iterations: number, confidence_level: number, random_seed: number, difference: string }
  limitations: string[]
  references: { title: string, source: string }[]
}

const splitLabels = { train: 'Pelatihan', validation: 'Validasi', held_out_test: 'Held-out test' }
const ranges = ['0 < durasi ≤30 menit', '30 < durasi ≤60 menit', 'Durasi >60 menit']
const count = new Intl.NumberFormat('id-ID').format
const percent = new Intl.NumberFormat('id-ID', { style: 'percent' }).format

function Protocol({ data }: { data: MethodologyData }) {
  const { dataset, evaluation_metrics: metrics, bootstrap } = data
  const masking = dataset.temporal_masking
  return <article className="method-article" aria-label="Protokol penelitian">
    <section>
      <h2 id="latar-belakang" tabIndex={-1}>{contents[0][1]}</h2>
      <p>{data.summary}</p>
      <dl className="method-definitions">{data.research_questions.map(({ id, question }) => <div key={id}><dt>{id}</dt><dd>{question}</dd></div>)}</dl>
    </section>
    <section>
      <h2 id="dataset-dan-split" tabIndex={-1}>{contents[1][1]}</h2>
      <p>Dataset versi {dataset.dataset_version} berisi {count(dataset.total_recipes)} resep dalam {count(dataset.total_groups)} grup. Resep serupa dikelompokkan dengan metode {dataset.grouping_method.toLowerCase()} sebelum memilih pembagian dengan {dataset.split_method} dan seed {dataset.split_seed}. Satu grup hanya muncul di satu split.</p>
      <ul>{dataset.class_distribution.map((row) => <li key={row.class_id}><strong>{row.class_name}</strong> · {ranges[row.class_id]} · {count(row.count)} resep</li>)}</ul>
      <div className="research-table-scroll" role="region" aria-label="Pembagian dataset" tabIndex={0}>
        <table className="research-table">
          <caption>Ukuran tiap split</caption>
          <thead><tr><th scope="col">Split</th><th scope="col">Resep</th><th scope="col">Grup resep</th></tr></thead>
          <tbody>{dataset.splits.map((row) => <tr key={row.split}><th scope="row">{splitLabels[row.split]}</th><td>{count(row.recipe_count)}</td><td>{count(row.group_count)}</td></tr>)}</tbody>
        </table>
      </div>
      <p>Protokol mengunci held-out test sebelum evaluasi akhir. Hasil validasi menggunakan split tersendiri.</p>
    </section>
    <section>
      <h2 id="preprocessing" tabIndex={-1}>{contents[2][1]}</h2>
      <ol>{data.preprocessing.map((item) => <li key={item}>{item}</li>)}</ol>
    </section>
    <section>
      <h2 id="eksperimen" tabIndex={-1}>{contents[3][1]}</h2>
      <p>E3 menjadi perbandingan utama antara model. E1 dan E2 menguji kontribusi tiap bidang teks, sedangkan E4 hingga E6 menguji pengaruh ekspresi durasi.</p>
      <dl className="method-definitions">
        {data.scenarios.map(({ id, description, input_field }) => <div key={id}><dt>{id.split('_')[0]}</dt><dd>{description} <code translate="no">{input_field}</code></dd></div>)}
      </dl>
      <h3>Model yang dipakai aplikasi</h3>
      <p>BiLSTM dan IndoBERT menggunakan checkpoint E3 dari seed yang tercantum di bawah. Ringkasan eksperimen neural menggabungkan seed {metrics.experiment_seeds.join(', ')}.</p>
      <dl className="method-models">{data.models.map((model) => <div key={model.model_id}>
        <dt>{model.display_name}</dt>
        <dd>{model.architecture}{model.deployment_seed !== null && <> · Seed deployment {model.deployment_seed}</>}{model.parameters !== null && <> · {count(model.parameters)} parameter</>}{model.max_sequence_length !== null && <> · Batas {count(model.max_sequence_length)} token</>}</dd>
      </div>)}</dl>
      <p>Dashboard juga menyajikan Text Length + LR dan Majority Classifier sebagai baseline evaluasi.</p>
    </section>
    <section>
      <h2 id="metrik" tabIndex={-1}>{contents[4][1]}</h2>
      <p><strong>{metrics.primary}</strong> menjadi metrik utama. Nilainya adalah rata-rata F1 pada tiga kelas dengan bobot yang sama. Quadratic Weighted Kappa (QWK) memberi penalti lebih besar pada prediksi yang meleset dua kategori.</p>
      <p>Metrik tambahan mencakup {metrics.additional.join(', ')}. Hasil neural diringkas dari tiga seed dan baseline dari satu run.</p>
    </section>
    <section>
      <h2 id="masking" tabIndex={-1}>{contents[5][1]}</h2>
      <p>Regex versi {masking.regex_version} mendeteksi {count(masking.detected_candidates)} kandidat ekspresi durasi. Setelah peninjauan konteks berbantuan AI, eksperimen menandai {count(masking.masked_expressions)} ekspresi pada {count(masking.masked_recipes)} resep. E4 dan E5 memakai token <code translate="no">{masking.mask_token}</code>, sedangkan E6 menghapus ekspresi yang ditandai.</p>
      {!masking.independent_validation && <p>Verifikasi independen oleh manusia belum dilakukan.</p>}
    </section>
    <section>
      <h2 id="paired-bootstrap" tabIndex={-1}>{contents[6][1]}</h2>
      <p>{bootstrap.difference} Pasangan dibandingkan pada grup yang sama pada setiap pengambilan ulang. Protokol menetapkan {count(bootstrap.iterations)} iterasi, interval kepercayaan {percent(bootstrap.confidence_level)}, dan seed bootstrap {bootstrap.random_seed}.</p>
      <p>Interval yang mencakup nol menyisakan ketidakpastian tentang arah selisih dan belum menetapkan kesetaraan.</p>
      <Link to="/research#bootstrap">Lihat interval bootstrap</Link>
    </section>
    <section>
      <h2 id="keterbatasan" tabIndex={-1}>{contents[7][1]}</h2>
      <ul>{data.limitations.map((item) => <li key={item}>{item}</li>)}</ul>
    </section>
    <section>
      <h2 id="referensi" tabIndex={-1}>{contents[8][1]}</h2>
      <ul className="method-references">{data.references.map(({ title, source }) => <li key={source}><strong>{title}</strong><span translate="no">{source}</span></li>)}</ul>
    </section>
  </article>
}

export default function Methodology() {
  const [attempt, setAttempt] = useState(0)
  const [result, setResult] = useState<{ attempt: number, data?: MethodologyData }>()
  const { hash } = useLocation()
  useEffect(() => {
    const controller = new AbortController()
    getJson<{ data: MethodologyData }>('/research/methodology', controller.signal).then(
      ({ data }) => { if (!controller.signal.aborted) setResult({ attempt, data }) },
      () => { if (!controller.signal.aborted) setResult({ attempt }) },
    )
    return () => controller.abort()
  }, [attempt])

  const data = result?.attempt === attempt ? result.data : undefined
  useEffect(() => {
    const target = contents.find(([id]) => hash === `#${id}`)?.[0]
    if (data && target) document.getElementById(target)?.scrollIntoView()
  }, [data, hash])

  const pageRef = useRef<HTMLDivElement>(null)
  usePageMotion(pageRef, '.research-intro, .research-toc', '.method-article section')

  return <div ref={pageRef} className="container research-page methodology-page">
    <header className="research-intro">
      <div><h1>Metodologi Penelitian</h1><p>Protokol eksperimen klasifikasi durasi resep Indonesia, dari pembagian dataset hingga evaluasi statistik.</p></div>
      <Link className="button outline" to="/research">Lihat Hasil Penelitian <ArrowRight aria-hidden="true" size={17} /></Link>
    </header>
    {result?.attempt !== attempt ? <p className="research-state" role="status">Memuat metodologi…</p>
      : !data ? <div className="research-state research-error"><p role="alert">Metodologi belum dapat dimuat.</p><button className="button outline" type="button" onClick={() => setAttempt(attempt + 1)}>Coba lagi</button></div>
      : !data.summary ? <p className="research-state" role="status">Isi metodologi belum tersedia.</p>
      : <div className="research-layout">
        <nav className="research-toc method-toc" aria-label="Daftar isi metodologi">
          <p>Daftar isi</p>
          <ul>{contents.map(([id, title]) => <li key={id}><a href={`#${id}`} aria-current={hash === `#${id}` ? 'location' : undefined}>{title}</a></li>)}</ul>
        </nav>
        <Protocol data={data} />
      </div>}
  </div>
}
