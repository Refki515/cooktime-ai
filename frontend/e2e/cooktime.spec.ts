import { expect, test } from '@playwright/test'
import AxeBuilder from '@axe-core/playwright'
import { mkdir } from 'node:fs/promises'
import type { PredictionResponse } from '../src/api'

const evidence = '../outputs/evidence/screenshots'
const landingTitle = 'Kenali Durasi Memasak.'
const routes = [
  { path:'/', slug:'landing', title:landingTitle },
  { path:'/analyze', slug:'analyzer', title:/Analisis Resep/ },
  { path:'/research', slug:'research', title:/Hasil Penelitian|Dashboard Penelitian/ },
  { path:'/methodology', slug:'methodology', title:/Metodologi/ },
] as const
const models = ['tfidf_lr','bilstm','indobert'] as const
const percent = new Intl.NumberFormat('id-ID', {style:'percent', maximumFractionDigits:2})

test.beforeAll(async () => { await mkdir(evidence, {recursive:true}) })

test('navigation, mobile menu, and not found', async ({page,request}) => {
  await page.goto('/')
  const heading = page.getByRole('heading', {level:1})
  await expect.soft(heading).toHaveText(landingTitle)
  await expect.soft(heading).toHaveAccessibleName(landingTitle)
  await expect.soft(page.locator('link[rel="icon"]')).toHaveAttribute('href', '/favicon.ico')
  const icon = await request.get('/favicon.ico')
  expect.soft(icon.status()).toBe(200)
  expect.soft(icon.headers()['content-type']).toMatch(/^image\/(?:x-icon|vnd\.microsoft\.icon)(?:;|$)/)
  expect.soft([...(await icon.body()).subarray(0, 4)]).toEqual([0, 0, 1, 0])
  await page.getByRole('link',{name:'Analisis resep',exact:true}).last().click()
  await expect(page).toHaveURL(/\/analyze$/)
  await page.getByRole('navigation',{name:'Navigasi utama'}).getByText('Hasil Penelitian').click()
  await expect(page).toHaveURL(/\/research$/)
  await page.getByRole('navigation',{name:'Navigasi utama'}).getByText('Metodologi').click()
  await expect(page).toHaveURL(/\/methodology$/)
  await page.setViewportSize({width:390,height:844})
  await page.getByRole('button',{name:'Buka menu'}).click()
  await page.getByRole('navigation',{name:'Navigasi utama'}).getByText('Beranda').click()
  await expect(page).toHaveURL(/\/$/)
  await expect(page.getByRole('button',{name:'Buka menu'})).toHaveAttribute('aria-expanded','false')
  await page.goto('/tidak-ada')
  await expect(page.getByRole('heading',{name:'Halaman tidak ditemukan'})).toBeVisible()
})

test('real prediction, probabilities, single-model input, length and reset', async ({page}) => {
  await page.goto('/analyze')
  const ingredients = page.getByLabel('Bahan makanan')
  const instructions = page.getByLabel('Instruksi memasak')
  await expect(ingredients).toBeVisible()
  await expect(instructions).toBeVisible()
  const submit = page.getByRole('button',{name:'Analisis Resep',exact:true})
  await submit.click()
  await expect(ingredients).toHaveAttribute('aria-invalid','true')
  await expect(ingredients).toBeFocused()
  await ingredients.fill('  \u200b  ')
  await instructions.fill('Masak 5 menit.')
  await submit.click()
  await expect(ingredients).toHaveAttribute('aria-invalid','true')
  await ingredients.fill('a'.repeat(12001))
  await submit.click()
  await expect(page.getByText(/Gunakan maksimal 12.000 karakter/)).toBeVisible()
  await page.getByRole('button',{name:'Gunakan contoh'}).click()
  await expect(ingredients).not.toHaveValue('')
  await expect(instructions).not.toHaveValue('')
  await page.screenshot({path:evidence+'/recipe-input.png',fullPage:true})

  const post = page.waitForResponse((res) => res.url().endsWith('/api/v1/predict') && res.request().method() === 'POST')
  await submit.click()
  const reply = await post
  expect(reply.status()).toBe(200)
  const data = await reply.json() as PredictionResponse
  expect(data.status).toBe('success')
  expect(data.results.map((row) => row.model_id)).toEqual(models)
  for (const item of data.results) {
    expect(item.status).toBe('success')
    if (item.status !== 'success') continue
    const card = page.getByRole('article',{name:item.display_name,exact:true})
    await expect(card).toBeVisible()
    await expect(card.getByText(item.predicted_class + ' · ' + item.duration_range,{exact:true})).toBeVisible()
    expect(item.probabilities.map((row) => row.class_id)).toEqual([0,1,2])
    expect(item.probabilities.reduce((sum,row) => sum + row.probability,0)).toBeCloseTo(1,5)
    expect(item.inference_time_ms).toBeGreaterThan(0)
    for (const row of item.probabilities) {
      await expect(card.getByText(percent.format(row.probability),{exact:true}).first()).toBeVisible()
    }
  }
  if (data.warnings.some((warning) => warning.code === 'MODEL_DISAGREEMENT')) {
    await expect(page.getByText(/Kategori prediksi berbeda/)).toBeVisible()
  }
  await page.screenshot({path:evidence+'/three-model-comparison.png',fullPage:true})
  await page.getByLabel('Model penelitian').selectOption('tfidf_lr')
  await ingredients.fill('Ｔelur, bawang merah, minyak')
  await instructions.fill('Aduk\u200b, lalu masak selama ５ menit.')
  const singlePost = page.waitForResponse((res) => res.url().endsWith('/api/v1/predict') && res.request().method() === 'POST')
  await submit.click()
  const single = await (await singlePost).json() as PredictionResponse
  expect(single.results.map((row) => row.model_id)).toEqual(['tfidf_lr'])
  await expect(page.getByRole('article',{name:'TF-IDF + LR',exact:true})).toBeVisible()
  await page.screenshot({path:evidence+'/prediction-result.png',fullPage:true})
  await page.getByRole('button',{name:'Reset',exact:true}).click()
  await expect(ingredients).toHaveValue('')
  await expect(page.getByText(/Hasil akan tampil/)).toBeVisible()
})

test('recipe display name does not change real prediction', async ({request}) => {
  const input = {ingredients:'Tahu, garam, minyak',instructions:'Goreng selama 6 menit.',models:['tfidf_lr']}
  const first = await request.post('/api/v1/predict',{data:{...input,recipe_name:'Nama A'}})
  const second = await request.post('/api/v1/predict',{data:{...input,recipe_name:'Nama B'}})
  expect(first.status()).toBe(200)
  expect(second.status()).toBe(200)
  const a = (await first.json()).results[0]
  const b = (await second.json()).results[0]
  expect(a.status).toBe('success')
  expect(b.predicted_class_id).toBe(a.predicted_class_id)
  expect(b.probabilities).toEqual(a.probabilities)
  const invalid = await request.post('/api/v1/predict',{data:{...input,models:['unregistered']}})
  expect(invalid.status()).toBe(422)
})

test('renders model disagreement from real predictions', async ({page,request}) => {
  const cases = [
    {ingredients:'Ayam, bawang putih, ketumbar, kunyit, daun salam', instructions:'Rebus ayam bersama bumbu selama 25 menit. Tiriskan, kemudian goreng selama 5 menit.'},
    {ingredients:'Telur, bawang merah, garam, minyak', instructions:'Iris bawang. Kocok telur, bumbui, lalu dadar.'},
    {ingredients:'Tahu, santan, serai, bawang putih, cabai', instructions:'Haluskan bumbu. Tumis hingga wangi. Tambahkan santan dan tahu, aduk perlahan sampai meresap.'},
    {ingredients:'Daging sapi, santan, lengkuas, serai, daun jeruk', instructions:'Ungkep daging dalam santan dan bumbu dengan api kecil selama dua jam. Aduk sesekali hingga bumbu menyusut.'},
  ]
  let differing: typeof cases[number] | undefined
  for (const candidate of cases) {
    const reply = await request.post('/api/v1/predict',{data:{...candidate,models}})
    expect(reply.status()).toBe(200)
    const payload = await reply.json() as PredictionResponse
    if (payload.warnings.some((warning) => warning.code === 'MODEL_DISAGREEMENT')) {
      differing = candidate
      break
    }
  }
  test.skip(!differing, 'The evaluated recipes yielded no differing class labels.')
  if (!differing) return
  await page.goto('/analyze')
  await page.getByLabel('Bahan makanan').fill(differing.ingredients)
  await page.getByLabel('Instruksi memasak').fill(differing.instructions)
  await page.getByRole('button',{name:'Analisis Resep',exact:true}).click()
  await expect(page.getByText(/Kategori prediksi berbeda/)).toBeVisible({timeout:30000})
})

test('network failure and duplicate submission', async ({page}) => {
  await page.goto('/analyze')
  await page.getByRole('button',{name:'Gunakan contoh'}).click()
  let count = 0
  await page.route('**/api/v1/predict', async (route) => {
    count++
    await new Promise((resolve) => setTimeout(resolve, 350))
    await route.abort('connectionrefused')
  })
  await page.getByRole('button',{name:'Analisis Resep',exact:true}).click()
  await expect(page.getByRole('button',{name:'Menganalisis…'})).toBeDisabled()
  await page.locator('form').evaluate((form) => (form as HTMLFormElement).requestSubmit())
  await expect(page.getByRole('alert')).toContainText(/Layanan belum dapat dihubungi/)
  expect(count).toBe(1)
})

const sections = ['overview','performance','per-class','confusion-matrices','ablation','temporal','prediction-flips','bootstrap','ordinal-errors','efficiency']
test('research uses all real sections and methodology loads', async ({page,request}) => {
  const seen = new Set<string>()
  page.on('response', (res) => {
    const match = new URL(res.url()).pathname.match(/\/api\/v1\/research\/([^/]+)$/)
    if (res.status() === 200 && match) seen.add(match[1])
  })
  await page.goto('/research')
  await expect(page.getByRole('heading',{level:1})).toHaveText(routes[2].title)
  await expect.poll(() => sections.every((item) => seen.has(item)), {timeout:25000}).toBe(true)
  const overview = await request.get('/api/v1/research/overview')
  const boot = await request.get('/api/v1/research/bootstrap')
  const perf = await request.get('/api/v1/research/performance')
  expect((await overview.json()).data.total_recipes).toBe(1400)
  expect((await boot.json()).data.rows).toHaveLength(19)
  expect((await perf.json()).data.rows).toHaveLength(5)
  await page.screenshot({path:evidence+'/research-dashboard.png',fullPage:true})
  const confusion = page.getByRole('heading',{name:/Confusion Matrix|Matriks kebingungan/i}).first()
  await expect(confusion).toBeVisible()
  await confusion.scrollIntoViewIfNeeded()
  await page.screenshot({path:evidence+'/confusion-matrix.png'})
  const ablation = page.getByRole('heading',{name:/Ablation|Ablasi/i}).first()
  await expect(ablation).toBeVisible()
  await ablation.scrollIntoViewIfNeeded()
  await page.screenshot({path:evidence+'/ablation-study.png'})
  await page.goto('/methodology')
  await expect(page.getByRole('heading',{level:1})).toHaveText(routes[3].title)
  await expect.poll(() => seen.has('methodology')).toBe(true)
  await page.screenshot({path:evidence+'/methodology.png',fullPage:true})
})

for (const width of [360,390,768,1024,1440]) {
  test('four routes and no page overflow at width ' + width, async ({page}) => {
    await page.setViewportSize({width,height:900})
    for (const route of routes) {
      await page.goto(route.path)
      await expect(page.getByRole('heading',{level:1})).toHaveText(route.title)
      if (route.slug === 'research') await expect(page.getByText(/1[.,]400/).first()).toBeVisible({timeout:20000})
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1)
      expect(overflow, route.path).toBe(false)
      if (width === 390 || width === 1440) await page.screenshot({path:evidence+'/'+route.slug+'-'+width+'.png'})
    }
  })
}

test('keyboard, focus and automated WCAG rules', async ({page}) => {
  await page.goto('/')
  await page.keyboard.press('Tab')
  await expect(page.getByRole('link',{name:'Lewati ke konten'})).toBeFocused()
  const ring = await page.getByRole('link',{name:'Lewati ke konten'}).evaluate((link) => {
    const style = getComputedStyle(link)
    return {type: style.outlineStyle, width: style.outlineWidth}
  })
  expect(ring).toEqual({type: 'solid', width: '3px'})
  await page.keyboard.press('Enter')
  await expect(page.locator('main')).toBeFocused()

  await page.addInitScript(() => {
    if (!/^\/analyze\/?$/i.test(location.pathname)) return
    const transition = { complete:false, frames:0, minOpacity:1, moving:false }
    Reflect.set(window, 'analyzerTransition', transition)
    let start: number | undefined
    function sample(time: number) {
      const panels = document.querySelectorAll('.analyzer-page .page-intro, .analyzer-page .recipe-form, .analyzer-page .results-panel')
      if (panels.length === 3) {
        start ??= time
        transition.frames++
        for (const panel of panels) {
          let opacity = 1
          for (let ancestor: Element | null = panel; ancestor; ancestor = ancestor.parentElement) {
            const style = getComputedStyle(ancestor)
            opacity *= Number(style.opacity)
            if (style.transform !== 'none' && !new DOMMatrix(style.transform).isIdentity) transition.moving = true
          }
          transition.minOpacity = Math.min(transition.minOpacity, opacity)
        }
      }
      if (start === undefined || time - start < 700) requestAnimationFrame(sample)
      else transition.complete = true
    }
    requestAnimationFrame(sample)
  })
  for (const reducedMotion of ['no-preference', 'reduce'] as const) {
    await page.emulateMedia({reducedMotion})
    await page.goto('/analyze')
    await page.waitForFunction(() => Reflect.get(window, 'analyzerTransition').complete)
    const transition: {frames:number, minOpacity:number, moving:boolean} = await page.evaluate(() => Reflect.get(window, 'analyzerTransition'))
    expect.soft(transition.frames, reducedMotion).toBeGreaterThan(1)
    expect.soft(transition.minOpacity, reducedMotion).toBe(1)
    expect.soft(transition.moving, reducedMotion).toBe(reducedMotion === 'no-preference')
  }

  for (const route of routes) {
    await page.goto(route.path)
    await expect(page.getByRole('heading',{level:1})).toHaveText(route.title)
    await expect(page.locator('main > div').first()).toHaveCSS('opacity', '1')
    const results = await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21aa','wcag22aa']).analyze()
    expect(results.violations.map(({id,nodes}) => ({id,targets:nodes.map(({target}) => target)})), route.path).toEqual([])
  }
})
