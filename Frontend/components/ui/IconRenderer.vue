<template>
  <span
    v-if="isCustom"
    class="icon-mask shrink-0"
    :style="{
      width: typeof size === 'number' ? `${size}px` : size,
      height: typeof size === 'number' ? `${size}px` : size,
      WebkitMaskImage: `url(/icons/${customFilename})`,
      maskImage: `url(/icons/${customFilename})`
    }"
    role="img"
    :aria-label="alt"
  ></span>
  <component :is="resolvedComponent" v-else :size="size" :weight="weight" />
</template>

<script setup lang="ts">
import { computed, defineAsyncComponent } from 'vue'
import { PhLink } from '@phosphor-icons/vue'

const props = withDefaults(defineProps<{
  icon: string | null | undefined // "custom:<filename>" | "phosphor:<IconName>"
  size?: number | string
  weight?: 'thin' | 'light' | 'regular' | 'bold' | 'fill' | 'duotone'
  alt?: string
}>(), {
  size: 20,
  weight: 'regular',
  alt: ''
})

const isCustom = computed(() => !!props.icon?.startsWith('custom:'))
const customFilename = computed(() => props.icon?.replace('custom:', '') ?? '')

// Carrega o componente Phosphor sob demanda (por nome), em vez de empacotar a biblioteca inteira
// (que tem ~1500 ícones) em todo lugar que renderiza um único ícone.
// O glob lê os arquivos direto do disco: o pacote não exporta "dist/icons/*", então um
// import() com o nome montado em string não era resolvido e todo ícone virava o PhLink.
// Cada ícone vira um chunk pequeno, baixado só quando aparece.
// (O PhLink fica fora: ele já vem importado acima, como reserva.)
const iconLoaders = import.meta.glob<any>(
  ['../../node_modules/@phosphor-icons/vue/dist/icons/Ph*.vue.mjs', '!../../node_modules/@phosphor-icons/vue/dist/icons/PhLink.vue.mjs'],
  { import: 'default' },
)
const loaderByName = new Map<string, () => Promise<any>>(
  Object.entries(iconLoaders).map(([path, load]) => [path.slice(path.lastIndexOf('/') + 1, -'.vue.mjs'.length), load]),
)
loaderByName.set('PhLink', () => Promise.resolve(PhLink))

const asyncCache = new Map<string, ReturnType<typeof defineAsyncComponent>>()

const resolvedComponent = computed(() => {
  const name = props.icon?.startsWith('phosphor:') ? props.icon.replace('phosphor:', '') : ''
  const load = loaderByName.get(name)
  if (!load) return PhLink

  if (!asyncCache.has(name)) {
    asyncCache.set(name, defineAsyncComponent({
      loader: () => load().catch(() => PhLink),
      errorComponent: PhLink
    }))
  }
  return asyncCache.get(name)
})
</script>
