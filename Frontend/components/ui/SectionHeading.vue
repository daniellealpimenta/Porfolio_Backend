<template>
  <header ref="headerRef" class="flex flex-wrap items-end justify-between gap-x-8 gap-y-4 mb-10 md:mb-12">
    <div class="flex flex-col gap-2 min-w-0">
      <span v-if="eyebrow" class="eyebrow flex items-center gap-3" data-heading-fade>
        <span ref="ruleRef" class="h-px w-5 shrink-0 bg-primary origin-left" aria-hidden="true"></span>
        {{ eyebrow }}
      </span>
      <component :is="as" :id="id" :class="as === 'h1' ? 'title-page' : 'title-section'">
        <slot name="title">
          <!-- Cada palavra sobe de trás de uma máscara; o texto inteiro fica para leitores de tela -->
          <span class="sr-only">{{ title }}</span>
          <span aria-hidden="true">
            <template v-for="(word, i) in words" :key="`${title}-${i}`">
              <span class="word-mask"><span class="word">{{ word }}</span></span>{{ i < words.length - 1 ? ' ' : '' }}
            </template>
          </span>
        </slot>
      </component>
      <p v-if="lead" class="text-lead mt-1" data-heading-fade>{{ lead }}</p>
    </div>
    <div v-if="$slots.action" class="shrink-0" data-heading-fade>
      <slot name="action" />
    </div>
  </header>
</template>

<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { gsap } from 'gsap'

const props = withDefaults(defineProps<{
  eyebrow?: string
  title?: string
  lead?: string
  as?: 'h1' | 'h2'
  id?: string
}>(), { as: 'h2' })

const words = computed(() => (props.title || '').split(/\s+/).filter(Boolean))

const headerRef = ref<HTMLElement | null>(null)
const ruleRef = ref<HTMLElement | null>(null)
let ctx: gsap.Context | null = null

// Entra uma vez no scroll (MASTER.md: 560ms, power3.out, 60ms entre palavras): o traço
// do eyebrow se estende, as palavras sobem da máscara e o resto sobe 24px.
// Reduzir movimento: o cabeçalho inteiro só aparece em 200ms.
onMounted(async () => {
  const header = headerRef.value
  if (!header) return
  const { ScrollTrigger } = await import('gsap/ScrollTrigger')
  gsap.registerPlugin(ScrollTrigger)
  if (!headerRef.value) return

  // Já na tela durante uma troca de página: a própria transição é a entrada
  if (document.documentElement.classList.contains('vt-active') && header.getBoundingClientRect().top < window.innerHeight) return

  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  ctx = gsap.context(() => {
    const wordEls = header.querySelectorAll('.word')
    const fades = header.querySelectorAll('[data-heading-fade]')
    const tl = gsap.timeline({
      paused: true,
      defaults: { duration: 0.56, ease: 'power3.out' },
      onComplete: () => gsap.set([header, ...wordEls, ...fades, ruleRef.value].filter(Boolean), { clearProps: 'all' }),
    })
    if (reduce) {
      tl.fromTo(header, { opacity: 0 }, { opacity: 1, duration: 0.2 })
    } else {
      tl.fromTo(fades, { opacity: 0, y: 24 }, { opacity: 1, y: 0, stagger: 0.06 }, 0)
        .fromTo(wordEls, { yPercent: 110 }, { yPercent: 0, stagger: 0.06 }, 0.08)
      if (ruleRef.value) tl.fromTo(ruleRef.value, { scaleX: 0 }, { scaleX: 1 }, 0)
    }
    tl.progress(0) // estado inicial aplicado já, antes do scroll chegar
    ScrollTrigger.create({ trigger: header, start: 'top 88%', once: true, onEnter: () => tl.play() })
  }, header)
})

onUnmounted(() => ctx?.revert())
</script>

<style scoped>
/* A máscara corta a palavra enquanto ela sobe; o respiro embaixo protege as descendentes */
.word-mask {
  display: inline-block;
  overflow: hidden;
  vertical-align: top;
  padding-bottom: 0.12em;
  margin-bottom: -0.12em;
}
.word {
  display: inline-block;
}
</style>
