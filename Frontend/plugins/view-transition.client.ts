// Marca o <html> enquanto uma View Transition de página roda, para o useReveal não
// esconder o que o navegador está fotografando (ver composables/useReveal.ts)
export default defineNuxtPlugin((nuxtApp) => {
  nuxtApp.hook('page:view-transition:start', (transition) => {
    const root = document.documentElement
    root.classList.add('vt-active')
    transition.finished.finally(() => root.classList.remove('vt-active'))
  })
})
