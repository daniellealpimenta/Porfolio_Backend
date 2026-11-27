<template>
  <div class="project-cover relative overflow-hidden bg-surface" :style="{ '--tone': `var(${tone})` }">
    <!-- Imagem horizontal preenche a capa. Print de celular (vertical) aparece
         inteiro, com uma cópia desfocada no fundo, em vez de cortar a tela do app -->
    <template v-if="image && !failed">
      <img v-if="portrait" :src="image" alt="" aria-hidden="true" loading="lazy" class="absolute inset-0 w-full h-full object-cover scale-110 blur-2xl opacity-60" />
      <img
        :src="image"
        :alt="alt || ''"
        loading="lazy"
        ref="imgEl"
        class="cover-img absolute"
        :class="portrait ? 'inset-y-[6%] left-1/2 -translate-x-1/2 h-[88%] w-auto rounded-md shadow-lg' : 'inset-0 w-full h-full object-cover'"
        @load="onLoad"
        @error="failed = true"
      />
      <!-- Selo do ícone sobre o print (nos cards), pra todo projeto ter a mesma marca -->
      <span
        v-if="badge && icon"
        class="absolute left-3 top-3 z-[1] grid place-items-center w-9 h-9 rounded-full bg-surface border border-divider"
        :style="{ color: 'var(--tone)' }"
        aria-hidden="true"
      >
        <IconRenderer :icon="icon" :size="20" weight="light" />
      </span>
    </template>
    <template v-else>
      <!-- Hachura em linha, a mesma do avatar, na cor da categoria. No cliente vira
           linhas de verdade (medidas pela capa), que se desenham como uma caneta -->
      <div ref="hatchBox" class="absolute inset-0" aria-hidden="true">
        <svg v-if="!lines.length" class="absolute inset-0 w-full h-full" preserveAspectRatio="none">
          <defs>
            <pattern :id="patternId" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">
              <line x1="0" y1="0" x2="0" y2="9" stroke="var(--tone)" stroke-width="1.2" />
            </pattern>
          </defs>
          <rect class="hatch" width="100%" height="100%" :fill="`url(#${patternId})`" />
        </svg>
        <template v-else>
          <svg class="absolute inset-0 w-full h-full">
            <g ref="drawGroup" class="hatch" stroke="var(--tone)" stroke-width="1.2">
              <line v-for="(x, i) in lines" :key="i" :x1="x" y1="0" :x2="x + size.h" :y2="size.h" />
            </g>
          </svg>
          <!-- Holofote: a mesma hachura, mais grossa, só no círculo do cursor (ProjectCard passa --spot-x/--spot-y) -->
          <svg class="hatch-spot absolute inset-0 w-full h-full">
            <g stroke="var(--tone)" stroke-width="2.4">
              <line v-for="(x, i) in lines" :key="i" :x1="x" y1="0" :x2="x + size.h" :y2="size.h" />
            </g>
          </svg>
        </template>
      </div>
      <!-- O ícone do projeto num recorte liso no meio da hachura; sem ícone, as iniciais -->
      <span
        ref="initialsEl"
        class="relative z-[1] grid place-items-center bg-surface font-bold small-caps tracking-wide leading-tight"
        :class="[
          icon ? (large ? 'rounded-md p-5 md:p-6' : 'rounded-md p-4') : 'rounded-sm px-3 py-0.5',
          !icon && (large ? 'text-5xl md:text-6xl' : 'text-4xl'),
        ]"
        :style="{ color: 'var(--tone)' }"
        aria-hidden="true"
      >
        <IconRenderer v-if="icon" :icon="icon" :size="large ? 88 : 56" weight="light" />
        <template v-else>{{ initials }}</template>
      </span>
    </template>
  </div>
</template>

<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, ref, useId, watch } from 'vue'
import { gsap } from 'gsap'
import IconRenderer from '~/components/ui/IconRenderer.vue'

const props = defineProps<{
  title: string
  categories?: string[]
  image?: string | null
  alt?: string // vazio nos cards, onde o título ao lado já descreve o projeto
  large?: boolean
  icon?: string | null
  badge?: boolean // mostra o ícone num selo também quando há print (cards)
}>()

const patternId = `hatch-${useId()}`

const imgEl = ref<HTMLImageElement | null>(null)
const portrait = ref(false)
const failed = ref(false) // imagem fora do ar: volta pra capa desenhada
function measure(img: HTMLImageElement) {
  portrait.value = img.naturalHeight > img.naturalWidth
}
function onLoad(e: Event) {
  measure(e.target as HTMLImageElement)
}
watch(() => props.image, () => { portrait.value = false; failed.value = false })
// Com SSR a imagem pode terminar de carregar antes do Vue ligar o @load
onMounted(() => {
  if (!imgEl.value?.complete) return
  if (imgEl.value.naturalWidth) measure(imgEl.value)
  else failed.value = true
})

// Hachura desenhada: linhas a 45° com 9px entre elas, medidas pelo tamanho da capa
const HATCH_GAP = 9 * Math.SQRT2 // distância horizontal entre linhas para 9px na perpendicular
const hatchBox = ref<HTMLElement | null>(null)
const drawGroup = ref<SVGGElement | null>(null)
const initialsEl = ref<HTMLElement | null>(null)
const size = ref({ w: 0, h: 0 })
const lines = computed(() => {
  const { w, h } = size.value
  if (!w || !h) return []
  const xs: number[] = []
  for (let x = -h; x < w; x += HATCH_GAP) xs.push(Math.round(x * 10) / 10)
  return xs
})

let observer: ResizeObserver | null = null
let drawTrigger: { kill: () => void } | null = null

// Cada capa se desenha uma vez por visita; voltar pra página não repete
const drawnThisVisit: Set<string> = (globalThis as any).__hatchDrawn ??= new Set<string>()

async function drawOnce() {
  if (drawnThisVisit.has(props.title) || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  await nextTick()
  const group = drawGroup.value
  if (!group || !hatchBox.value) return
  drawnThisVisit.add(props.title)
  // Toda linha tem o mesmo comprimento (a diagonal da altura)
  const len = size.value.h * Math.SQRT2
  const segments = group.querySelectorAll('line')
  gsap.set(segments, { strokeDasharray: len, strokeDashoffset: len })
  if (initialsEl.value) gsap.set(initialsEl.value, { opacity: 0, y: 12 })

  const { ScrollTrigger } = await import('gsap/ScrollTrigger')
  gsap.registerPlugin(ScrollTrigger)
  drawTrigger = ScrollTrigger.create({
    trigger: hatchBox.value,
    start: 'top 92%',
    once: true,
    onEnter() {
      // MASTER.md: 420ms por linha, power2.out, as linhas espalhadas em 600ms
      gsap.to(segments, {
        strokeDashoffset: 0,
        duration: 0.42,
        ease: 'power2.out',
        stagger: { amount: 0.6 },
        onComplete: () => gsap.set(segments, { clearProps: 'strokeDasharray,strokeDashoffset' }),
      })
      if (initialsEl.value) gsap.to(initialsEl.value, { opacity: 1, y: 0, duration: 0.56, ease: 'power3.out', delay: 0.3, clearProps: 'opacity,transform' })
    },
  })
}

watch(hatchBox, (box) => {
  observer?.disconnect()
  if (!box) return
  observer = new ResizeObserver(([entry]) => {
    const { width, height } = entry.contentRect
    size.value = { w: Math.round(width), h: Math.round(height) }
  })
  observer.observe(box)
}, { flush: 'post' })

// A primeira medição troca o pattern pelas linhas: é aí que o desenho começa
watch(() => lines.value.length > 0, (ready) => { if (ready) drawOnce() })

onUnmounted(() => {
  observer?.disconnect()
  drawTrigger?.kill()
})

// Cor da categoria principal (tokens da paleta ativa, então segue tema e modo)
const TONES: Record<string, string> = {
  mobile: '--color-accent-1',
  frontend: '--color-primary',
  backend: '--color-secondary',
  fullstack: '--color-secondary',
  datascience: '--color-accent-3',
  gamedev: '--color-accent-2',
}
const tone = computed(() => {
  const first = (props.categories?.[0] || '').toLowerCase()
  return TONES[first] || '--color-muted'
})

// Iniciais das duas primeiras palavras com letra (ignora "-", ":", parênteses)
const initials = computed(() =>
  props.title
    .replace(/[^\p{L}\p{N}\s]/gu, ' ')
    .split(/\s+/)
    .filter(w => /\p{L}/u.test(w))
    .slice(0, 2)
    .map(w => w[0].toUpperCase())
    .join(''),
)
</script>

<style scoped>
.project-cover {
  display: grid;
  place-items: center;
}
.cover-img {
  /* "scale" e não "transform", pra não desfazer o translate que centraliza o print vertical */
  transition: scale var(--dur-slow) var(--ease-out);
}
.hatch {
  opacity: 0.55;
}
.hatch-spot {
  opacity: 0;
  transition: opacity var(--dur-base) var(--ease-out);
  -webkit-mask: radial-gradient(120px circle at var(--spot-x, 50%) var(--spot-y, 50%), #000 0, transparent 70%);
  mask: radial-gradient(120px circle at var(--spot-x, 50%) var(--spot-y, 50%), #000 0, transparent 70%);
}
</style>

<style>
/* Fora do bloco scoped de propósito: com :global() o Vue compilava só ".group:hover"
   e todo elemento com a classe "group" (ex: os botões da órbita) andava 12px pro lado.
   Aqui a regra só alcança a capa (MASTER.md: o holofote acende a hachura no hover). */
.group:hover .project-cover .hatch-spot {
  opacity: 1;
}
/* Sem mouse não há cursor pra seguir */
.no-fine-pointer .project-cover .hatch-spot {
  display: none;
}
.group:hover .project-cover .cover-img,
.group:focus-within .project-cover .cover-img {
  scale: 1.03;
}
</style>
