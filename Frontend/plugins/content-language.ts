import { watch } from 'vue'

// Quando o visitante troca PT/EN, troca também os textos que vieram do banco
// (bio, projetos, habilidades...). Um watcher só, aqui, em vez de um por componente.
export default defineNuxtPlugin(() => {
  const { lang } = useLanguage()
  const { applyLanguage } = usePortfolioApi()
  watch(lang, l => applyLanguage(l))
})
