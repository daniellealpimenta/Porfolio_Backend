<template>
  <div>
    <!-- Em telas estreitas a órbita não cabe com os rótulos: vira uma lista, separada por tipo -->
    <div v-if="narrow" ref="listRef" class="flex flex-col gap-10">
      <section v-for="group in groups" :key="group.kind" class="flex flex-col gap-4">
        <h3 class="eyebrow">{{ group.label }}</h3>
        <ul class="flex flex-col gap-4">
          <li v-for="item in group.items" :key="item.id" class="card p-5 flex gap-4">
            <span class="w-11 h-11 shrink-0 rounded-full grid place-items-center border" :class="kindClass(item.kind)">
              <IconRenderer :icon="item.icon || FALLBACK_ICON[item.kind]" :size="18" weight="fill" />
            </span>
            <div class="flex flex-col gap-1 min-w-0">
              <h4 class="title-item">{{ item.title }}</h4>
              <p v-if="item.description" class="text-sm text-muted leading-relaxed">{{ item.description }}</p>
            </div>
          </li>
        </ul>
      </section>
    </div>

    <template v-else>
      <div
        ref="containerRef"
        class="relative w-full flex items-center justify-center"
        :style="{ height: `${radius * 2 + 220}px` }"
        @click="close"
      >
        <!-- Centro e órbita -->
        <div class="absolute w-16 h-16 rounded-full border border-divider bg-surface grid place-items-center" aria-hidden="true">
          <span class="w-3 h-3 rounded-full bg-primary"></span>
        </div>
        <div
          class="absolute rounded-full border border-dashed border-divider"
          :style="{ width: `${radius * 2}px`, height: `${radius * 2}px` }"
          aria-hidden="true"
        ></div>

        <!-- Nós -->
        <div
          v-for="(item, index) in traits"
          :key="item.id"
          class="node absolute"
          :style="nodeStyle(index, item)"
        >
          <button
            type="button"
            class="group relative flex flex-col items-center gap-2"
            :aria-expanded="activeId === item.id"
            @click.stop="toggle(item.id, index)"
          >
            <span
              class="w-11 h-11 rounded-full grid place-items-center border transition-colors duration-fast ease-out"
              :class="activeId === item.id ? activeClass(item.kind) : kindClass(item.kind)"
            >
              <IconRenderer :icon="item.icon || FALLBACK_ICON[item.kind]" :size="18" weight="fill" />
            </span>
            <span
              class="whitespace-nowrap text-sm font-semibold small-caps tracking-wide transition-colors duration-fast ease-out"
              :class="activeId === item.id ? 'text-primary' : 'text-text group-hover:text-primary'"
            >{{ item.title }}</span>
          </button>

          <!-- Detalhe do nó -->
          <Transition name="pop">
            <div
              v-if="activeId === item.id"
              class="card absolute top-[5.5rem] left-1/2 -translate-x-1/2 w-72 p-5 z-50 text-left flex flex-col gap-2"
              @click.stop
            >
              <span class="chip self-start" :class="item.kind === 'value' ? 'text-primary border-primary' : 'text-secondary border-secondary'">
                {{ t(item.kind === 'value' ? 'traits.value' : 'traits.hobby') }}
              </span>
              <h4 class="title-item">{{ item.title }}</h4>
              <p v-if="item.description" class="text-sm text-muted leading-relaxed">{{ item.description }}</p>
            </div>
          </Transition>
        </div>
      </div>

      <!-- Legenda das cores -->
      <ul class="flex justify-center gap-6 text-sm text-muted small-caps tracking-wide" aria-hidden="true">
        <li class="flex items-center gap-2"><span class="w-2.5 h-2.5 rounded-full bg-primary"></span>{{ t('traits.values') }}</li>
        <li class="flex items-center gap-2"><span class="w-2.5 h-2.5 rounded-full bg-secondary"></span>{{ t('traits.hobbies') }}</li>
      </ul>
    </template>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import type { Trait } from '~/composables/usePortfolioApi'
import { useI18n } from '~/composables/useI18n'
import IconRenderer from '~/components/ui/IconRenderer.vue'

const props = defineProps<{ traits: Trait[] }>()

const { t } = useI18n()

const FALLBACK_ICON = { value: 'phosphor:PhCompass', hobby: 'phosphor:PhSparkle' } as const

const groups = computed(() => [
  { kind: 'value' as const, label: t('traits.values'), items: props.traits.filter(i => i.kind === 'value') },
  { kind: 'hobby' as const, label: t('traits.hobbies'), items: props.traits.filter(i => i.kind === 'hobby') },
].filter(g => g.items.length))

// Valores na cor primária, hobbies na secundária
function kindClass(kind: Trait['kind']) {
  return kind === 'value'
    ? 'bg-surface text-primary border-border group-hover:border-primary'
    : 'bg-surface text-secondary border-border group-hover:border-secondary'
}
function activeClass(kind: Trait['kind']) {
  return kind === 'value' ? 'bg-primary text-background border-primary' : 'bg-secondary text-background border-secondary'
}

const activeId = ref<string | null>(null)
// Parada por padrão (MASTER.md: nada em loop). Só gira, uma vez, para trazer o nó clicado ao topo.
const rotation = ref(-90)
const containerRef = ref<HTMLDivElement | null>(null)
const listRef = ref<HTMLDivElement | null>(null)

// Raio acompanha a largura (a órbita fixa de 512px estourava no celular)
const radius = ref(256)
const narrow = ref(false)
// Espaço mínimo de arco por nó, pro rótulo ("Aprender sempre") não encostar no vizinho
const MIN_ARC = 120
function measure() {
  const w = (containerRef.value || listRef.value)?.parentElement?.clientWidth || window.innerWidth
  radius.value = Math.max(160, Math.min(256, w / 2 - 110))
  const arc = (2 * Math.PI * radius.value) / Math.max(1, props.traits.length)
  narrow.value = w < 640 || arc < MIN_ARC
}
watch(() => props.traits.length, measure)
onMounted(() => {
  measure()
  window.addEventListener('resize', measure)
})
onUnmounted(() => window.removeEventListener('resize', measure))

function close() {
  activeId.value = null
}

function toggle(id: string, index: number) {
  if (activeId.value === id) return close()
  activeId.value = id
  // Menor caminho até o topo (-90°), pra não dar a volta inteira
  let next = -90 - (index / props.traits.length) * 360
  while (next - rotation.value > 180) next -= 360
  while (rotation.value - next > 180) next += 360
  rotation.value = next
}

function nodeStyle(index: number, item: Trait) {
  const radian = (((index / props.traits.length) * 360 + rotation.value) * Math.PI) / 180
  const active = props.traits.find(i => i.id === activeId.value)
  // Com um nó aberto, os do mesmo tipo continuam acesos e os outros apagam
  const dimmed = !!active && active.id !== item.id && active.kind !== item.kind
  return {
    transform: `translate(${radius.value * Math.cos(radian)}px, ${radius.value * Math.sin(radian)}px)`,
    zIndex: activeId.value === item.id ? 200 : 100,
    opacity: dimmed ? 0.45 : 1,
  }
}
</script>

<style scoped>
/* Girar até o nó clicado: transform + opacidade, 560ms power3.out */
.node {
  transition: transform var(--dur-slow) var(--ease-out), opacity var(--dur-base) var(--ease-out);
}
.pop-enter-active { transition: opacity var(--dur-base) var(--ease-out), transform var(--dur-base) var(--ease-out); }
.pop-leave-active { transition: opacity var(--dur-fast) ease-in; }
.pop-enter-from { opacity: 0; transform: translate(-50%, 8px); }
.pop-leave-to { opacity: 0; }

@media (prefers-reduced-motion: reduce) {
  .node { transition: opacity var(--dur-base) var(--ease-out); }
}
</style>
