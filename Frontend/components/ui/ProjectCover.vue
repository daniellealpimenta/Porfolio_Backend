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
    </template>
    <template v-else>
      <!-- Hachura em linha, a mesma do avatar, na cor da categoria -->
      <svg class="absolute inset-0 w-full h-full" aria-hidden="true" preserveAspectRatio="none">
        <defs>
          <pattern :id="patternId" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">
            <line x1="0" y1="0" x2="0" y2="9" stroke="var(--tone)" stroke-width="1.2" />
          </pattern>
        </defs>
        <rect class="hatch" x="-10%" y="0" width="120%" height="100%" :fill="`url(#${patternId})`" />
      </svg>
      <span
        class="relative z-[1] rounded-sm bg-surface px-3 py-0.5 font-bold small-caps tracking-wide leading-tight"
        :class="large ? 'text-5xl md:text-6xl' : 'text-4xl'"
        :style="{ color: 'var(--tone)' }"
        aria-hidden="true"
      >{{ initials }}</span>
    </template>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, useId, watch } from 'vue'

const props = defineProps<{
  title: string
  categories?: string[]
  image?: string | null
  alt?: string // vazio nos cards, onde o título ao lado já descreve o projeto
  large?: boolean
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
  transition: transform var(--dur-slow) var(--ease-out);
}
</style>

<style>
/* Fora do bloco scoped de propósito: com :global() o Vue compilava só ".group:hover"
   e todo elemento com a classe "group" (ex: os botões da órbita) andava 12px pro lado.
   Aqui a regra só alcança a hachura da capa (MASTER.md: a hachura desliza no hover). */
.group:hover .project-cover .hatch,
.group:focus-within .project-cover .hatch {
  transform: translateX(-12px);
}
.group:hover .project-cover .cover-img,
.group:focus-within .project-cover .cover-img {
  scale: 1.03;
}
</style>
