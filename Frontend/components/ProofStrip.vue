<template>
  <dl class="proof grid grid-cols-3 border-y border-divider" :aria-label="t('proof.label')">
    <div v-for="(item, i) in items" :key="i" class="flex flex-col gap-1 py-3 pr-3">
      <dt class="order-2 text-sm text-muted leading-snug">{{ item.label }}</dt>
      <dd class="order-1 flex items-baseline gap-2 text-2xl md:text-3xl font-bold text-text tabular-nums leading-none">
        <span :ref="el => (valueEls[i] = el as HTMLElement)">{{ format(item.value, item.decimals) }}</span>
        <!-- Estrelas preenchidas na proporção da nota (4,9 de 5) -->
        <span v-if="item.stars" class="stars relative text-sm md:text-base tracking-[2px] text-divider font-normal" aria-hidden="true">
          ★★★★★<span ref="starsFill" class="absolute inset-0 text-primary" :style="{ clipPath: starsClip(item.value) }">★★★★★</span>
        </span>
      </dd>
    </div>
  </dl>
</template>

<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'
import { gsap } from 'gsap'
import { useI18n } from '~/composables/useI18n'

export interface ProofItem {
  value: number
  label: string
  decimals?: number
  stars?: boolean // nota de 0 a 5
}

const props = defineProps<{
  items: ProofItem[]
  play?: boolean // vira true quando a frase do hero termina de se digitar
}>()

const { t, locale } = useI18n()
const valueEls = ref<HTMLElement[]>([])
const starsFill = ref<HTMLElement[]>([])

const format = (v: number, decimals = 0) => v.toLocaleString(locale.value, { minimumFractionDigits: decimals, maximumFractionDigits: decimals })
const starsClip = (rating: number) => `inset(0 ${100 - (rating / 5) * 100}% 0 0)`

// No servidor e sem JS os números já aparecem certos; a contagem roda uma vez no cliente
let armed = false
let played = false
onMounted(() => {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  armed = true
  valueEls.value.forEach((el, i) => { if (el) el.textContent = format(0, props.items[i]?.decimals) })
  starsFill.value.forEach(el => gsap.set(el, { clipPath: 'inset(0 100% 0 0)' }))
  if (props.play) run()
})

watch(() => props.play, (now) => { if (now) run() })

// MASTER.md: contagem de 900ms em power2.out; as estrelas enchem 300ms depois, em 700ms
function run() {
  if (!armed || played) return
  played = true
  props.items.forEach((item, i) => {
    const el = valueEls.value[i]
    if (!el) return
    const counter = { v: 0 }
    gsap.to(counter, {
      v: item.value,
      duration: 0.9,
      ease: 'power2.out',
      onUpdate: () => { el.textContent = format(counter.v, item.decimals) },
      onComplete: () => { el.textContent = format(item.value, item.decimals) },
    })
  })
  const rated = props.items.find(item => item.stars)
  const fill = starsFill.value[0]
  if (rated && fill) gsap.to(fill, { clipPath: starsClip(rated.value), duration: 0.7, ease: 'power3.out', delay: 0.3 })
}

// Depois da contagem, números novos (outro idioma, mais projetos) só trocam de valor
watch(() => props.items.map(i => i.value).join(), () => {
  if (!played && armed) return
  valueEls.value.forEach((el, i) => { if (el && props.items[i]) el.textContent = format(props.items[i].value, props.items[i].decimals) })
}, { flush: 'post' })
</script>
