import { useEffect, useRef, useState } from 'react'
import { ArrowRight, BookOpen, ListChecks, ScanText } from 'lucide-react'
import { Link } from 'react-router-dom'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { motion, MotionConfig } from 'motion/react'
import { getJson } from '../api'

interface Overview {
  data: { total_recipes: number; class_distribution: unknown[]; splits: { split: string; recipe_count: number }[] }
}

const format = new Intl.NumberFormat('id-ID')
const duration = [
  { name: 'Fast', range: '≤30 menit', note: 'Masakan tumis, telur, atau olahan cepat saji.' },
  { name: 'Medium', range: '>30 hingga 60 menit', note: 'Hidangan berkuah atau berbumbu sedang.' },
  { name: 'Slow', range: '>60 menit', note: 'Masakan ungkep, santan kental, atau rebusan lama.' },
]

export default function Home() {
  const [overview, setOverview] = useState<Overview['data']>()
  const [modelCount, setModelCount] = useState<number>()
  const [failed, setFailed] = useState(false)
  const rootRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const controller = new AbortController()
    getJson<Overview>('/research/overview', controller.signal)
      .then((response) => setOverview(response.data))
      .catch(() => {
        if (!controller.signal.aborted) setFailed(true)
      })
    getJson<{ models: unknown[] }>('/models', controller.signal)
      .then((response) => setModelCount(response.models.length))
      .catch(() => {
        if (!controller.signal.aborted) setFailed(true)
      })
    return () => controller.abort()
  }, [])

  useEffect(() => {
    const scope = rootRef.current
    if (!scope || typeof window === 'undefined' || typeof window.matchMedia !== 'function') return
    gsap.registerPlugin(ScrollTrigger)
    const mm = gsap.matchMedia()
    mm.add('(prefers-reduced-motion: no-preference)', () => {
      const ctx = gsap.context(() => {
        gsap.from('.gsap-hero-item', {
          y: 20,
          opacity: 0,
          duration: 0.65,
          stagger: 0.09,
          ease: 'power2.out',
          clearProps: 'transform,opacity',
        })
        gsap.from('.gsap-hero-visual', {
          scale: 0.97,
          opacity: 0,
          duration: 0.8,
          ease: 'power2.out',
          clearProps: 'transform,opacity',
        })
        gsap.utils.toArray<HTMLElement>('.gsap-reveal').forEach((el) => {
          gsap.from(el, {
            y: 22,
            opacity: 0,
            duration: 0.6,
            ease: 'power2.out',
            clearProps: 'transform,opacity',
            scrollTrigger: {
              trigger: el,
              start: 'top 86%',
              once: true,
            },
          })
        })
      }, scope)
      return () => ctx.revert()
    })
    return () => mm.revert()
  }, [])

  const heldOut = overview?.splits.find((split) => split.split === 'test' || split.split === 'held_out_test')

  return (
    <MotionConfig reducedMotion="user">
      <div ref={rootRef}>
        <section className="hero-editorial">
          <div className="container hero-grid">
            <div className="hero-copy">
              <p className="eyebrow gsap-hero-item">Riset resep Indonesia</p>
              <h1 className="gsap-hero-item">
                <span>Kenali</span>{' '}
                <span>Durasi</span>{' '}
                <span className="hero-line-accent">Memasak.</span>
              </h1>
              <p className="lede gsap-hero-item">
                Analisis bahan makanan dan instruksi memasak menggunakan model klasifikasi yang dikembangkan melalui penelitian resep Indonesia.
              </p>
              <div className="actions gsap-hero-item">
                <motion.div whileHover={{ y: -2 }} whileTap={{ scale: 0.98 }}>
                  <Link className="button primary" to="/analyze">
                    Analisis resep <ArrowRight size={16} aria-hidden="true" />
                  </Link>
                </motion.div>
                <motion.div whileHover={{ y: -2 }} whileTap={{ scale: 0.98 }}>
                  <Link className="button outline" to="/research">
                    Lihat hasil penelitian
                  </Link>
                </motion.div>
              </div>
            </div>
            <figure className="hero-visual gsap-hero-visual">
              <div className="hero-blend-frame">
                <img
                  src="/rempah-indonesia.jpg"
                  width="960"
                  height="1299"
                  fetchPriority="high"
                  alt="Ragam bumbu dapur Indonesia, termasuk bawang merah, kunyit dan serai."
                />
                <div className="hero-blend-fade" aria-hidden="true" />
              </div>
              <figcaption>
                Foto M Joko Apriyo Putro ·{' '}
                <a href="https://commons.wikimedia.org/wiki/File:Ragam_Rempah_dan_Bumbu_Dapur.jpg">
                  Sumber Wikimedia Commons
                </a>{' '}
                · <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a> · tampilan dipotong mengikuti layar
              </figcaption>
            </figure>
          </div>
        </section>

        <section aria-label="Ringkasan penelitian" className="fact-band gsap-reveal">
          <div className="container">
            {overview && modelCount !== undefined && heldOut ? (
              <dl className="facts">
                {[
                  [overview.total_recipes, 'Resep Indonesia'],
                  [overview.class_distribution.length, 'Kategori durasi'],
                  [modelCount, 'Model penelitian'],
                  [heldOut.recipe_count, 'Resep held-out test'],
                ].map(([count, label]) => (
                  <div key={label}>
                    <dt>{label}</dt>
                    <dd>{format.format(Number(count))}</dd>
                  </div>
                ))}
              </dl>
            ) : (
              <p role="status">{failed ? 'Ringkasan riset belum tersedia.' : 'Memuat ringkasan riset…'}</p>
            )}
          </div>
        </section>

        <section className="container about-editorial gsap-reveal" aria-labelledby="about-research-heading">
          <div className="about-collage">
            <div className="about-card-main">
              <p className="eyebrow">Tiga pendekatan model</p>
              <p>
                Setiap resep diproses dengan normalisasi teks yang sama lalu dievaluasi pada tiga model: baseline{' '}
                <strong>TF-IDF + LR</strong>, jaringan sekuensial <strong>BiLSTM</strong>, dan transformer{' '}
                <strong>IndoBERT</strong>.
              </p>
            </div>
            <motion.div className="about-card-float" whileHover={{ y: -3 }}>
              <strong>Deployment seed 42 · CPU</strong>
              <span>Evaluasi riset dirangkum dari 3 random seed pada 203 resep held-out test.</span>
            </motion.div>
          </div>
          <div>
            <p className="eyebrow">Tentang penelitian</p>
            <h2 id="about-research-heading">Klasifikasi durasi berbasis teks resep</h2>
            <p className="lede">
              CookTime AI memetakan teks bahan dan langkah memasak ke dalam tiga kelas durasi metadata resep, lengkap dengan interval bootstrap dan analisis kesalahan ordinal.
            </p>
            <Link className="button outline" to="/methodology">
              Pelajari metodologi
            </Link>
          </div>
        </section>

        <section className="container how-section gsap-reveal">
          <p className="eyebrow">Cara kerja</p>
          <h2>Dari teks resep ke kategori durasi</h2>
          <ol className="steps">
            <motion.li whileHover={{ y: -3 }} transition={{ duration: 0.18 }}>
              <BookOpen aria-hidden="true" />
              <h3>Masukkan resep</h3>
              <p>Isi bahan dan instruksi memasak.</p>
            </motion.li>
            <motion.li whileHover={{ y: -3 }} transition={{ duration: 0.18 }}>
              <ScanText aria-hidden="true" />
              <h3>Jalankan analisis</h3>
              <p>Pilih satu model atau bandingkan ketiganya.</p>
            </motion.li>
            <motion.li whileHover={{ y: -3 }} transition={{ duration: 0.18 }}>
              <ListChecks aria-hidden="true" />
              <h3>Bandingkan prediksi</h3>
              <p>Lihat kategori, probabilitas kelas, dan waktu inferensi.</p>
            </motion.li>
          </ol>
        </section>

        <section className="container categories gsap-reveal" aria-labelledby="duration-heading">
          <h2 id="duration-heading">Kategori durasi</h2>
          <dl className="category-list">
            {duration.map((item) => (
              <motion.div key={item.name} whileHover={{ y: -3 }} transition={{ duration: 0.18 }}>
                <dt>
                  <span className={'class-tag ' + item.name.toLowerCase()}>{item.name}</span>
                </dt>
                <dd>
                  <strong>{item.range}</strong>
                  <br />
                  {item.note}
                </dd>
              </motion.div>
            ))}
          </dl>
        </section>

        <section className="quote-band gsap-reveal">
          <div className="container home-research">
            <div>
              <blockquote>
                “Prediksi memperkirakan kategori durasi dari metadata resep, bukan menggantikan waktu memasak aktual.”
              </blockquote>
              <p>
                Pelajari sumber data, protokol pembagian grup, dan keterbatasan penelitian sebelum menafsirkan probabilitas model.
              </p>
            </div>
            <motion.div whileHover={{ y: -2 }} whileTap={{ scale: 0.98 }}>
              <Link className="button outline" to="/methodology">
                Baca metodologi
              </Link>
            </motion.div>
          </div>
        </section>
      </div>
    </MotionConfig>
  )
}
