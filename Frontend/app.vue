<template>
  <NuxtLayout>
    <NuxtPage :transition="pageTransition" />
  </NuxtLayout>
</template>

<script setup lang="ts">
import { useI18n } from '~/composables/useI18n'

const { lang } = useI18n()

// Com View Transitions (nuxt.config: experimental.viewTransition) a troca de página é
// feita pelo navegador; a transição do Vue fica só para quem não tem a API.
// Não muda o HTML, então o valor diferente entre servidor e cliente não quebra a hidratação.
const pageTransition = import.meta.client && 'startViewTransition' in document
  ? false
  : { name: 'page', mode: 'out-in' as const }
useHead(() => ({ htmlAttrs: { lang: lang.value === 'en' ? 'en' : 'pt-BR' } }))
</script>
