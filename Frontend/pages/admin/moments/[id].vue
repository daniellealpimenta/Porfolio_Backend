<template>
  <div class="max-w-2xl">
    <div class="mb-6 flex items-center gap-4">
      <NuxtLink to="/admin/moments" class="w-10 h-10 rounded-full bg-surface border border-border flex items-center justify-center text-muted hover:text-text hover:bg-background transition-colors">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="19" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/></svg>
      </NuxtLink>
      <h1 class="text-h2 m-0 text-text">Editar Momento</h1>
    </div>

    <form @submit.prevent="handleSubmit" class="bg-surface border border-border rounded-2xl p-6 space-y-6">
      <div class="grid gap-6 sm:grid-cols-2">
        <div>
          <label for="m-title" class="block text-meta text-xs text-muted mb-2">Título *</label>
          <input id="m-title" v-model="form.title" type="text" required maxlength="120" placeholder="Viagem ao Vale do Silício" class="w-full bg-background border border-border rounded-xl px-4 py-3 text-text text-body focus:outline-none focus:border-primary transition-colors">
        </div>
        <div>
          <label for="m-title-en" class="block text-meta text-xs text-muted mb-2">Título em inglês (opcional)</label>
          <input id="m-title-en" v-model="form.title_en" type="text" maxlength="120" placeholder="Trip to Silicon Valley" class="w-full bg-background border border-border rounded-xl px-4 py-3 text-text text-body focus:outline-none focus:border-primary transition-colors">
        </div>
      </div>

      <div class="grid gap-6 sm:grid-cols-3">
        <div>
          <label for="m-category" class="block text-meta text-xs text-muted mb-2">Categoria</label>
          <select id="m-category" v-model="form.category" class="w-full bg-background border border-border rounded-xl px-4 py-3 text-text text-body focus:outline-none focus:border-primary transition-colors">
            <option value="">Sem categoria</option>
            <option value="trip">Viagem</option>
            <option value="work">Trabalho</option>
            <option value="event">Evento</option>
          </select>
        </div>
        <div>
          <label for="m-location" class="block text-meta text-xs text-muted mb-2">Local</label>
          <input id="m-location" v-model="form.location" type="text" maxlength="120" placeholder="San Francisco, EUA" class="w-full bg-background border border-border rounded-xl px-4 py-3 text-text text-body focus:outline-none focus:border-primary transition-colors">
        </div>
        <div>
          <label for="m-date" class="block text-meta text-xs text-muted mb-2">Data</label>
          <input id="m-date" v-model="form.date" type="date" class="w-full bg-background border border-border rounded-xl px-4 py-3 text-text text-body focus:outline-none focus:border-primary transition-colors">
        </div>
      </div>

      <div>
        <label for="m-desc" class="block text-meta text-xs text-muted mb-2">Descrição</label>
        <textarea id="m-desc" v-model="form.description" rows="5" placeholder="O que você viveu, aprendeu ou conheceu" class="w-full bg-background border border-border rounded-xl px-4 py-3 text-text text-body focus:outline-none focus:border-primary transition-colors"></textarea>
      </div>
      <div>
        <label for="m-desc-en" class="block text-meta text-xs text-muted mb-2">Descrição em inglês (opcional)</label>
        <textarea id="m-desc-en" v-model="form.description_en" rows="5" class="w-full bg-background border border-border rounded-xl px-4 py-3 text-text text-body focus:outline-none focus:border-primary transition-colors"></textarea>
      </div>

      <div>
        <label for="m-photos" class="block text-meta text-xs text-muted mb-2">Fotos</label>
        <PhotoListField id="m-photos" v-model="form.photos" />
      </div>

      <div v-if="errorMsg" class="text-sm text-red-400 bg-red-500/10 border border-red-500/20 rounded-xl p-3">
        {{ errorMsg }}
      </div>

      <div class="pt-4 border-t border-border flex justify-end">
        <button type="submit" :disabled="saving" class="btn-cta bg-primary text-background px-6 py-3 rounded-xl hover:opacity-90 disabled:opacity-50 transition-all flex items-center gap-2">
          <span v-if="saving">Salvando...</span>
          <span v-else>Salvar Alterações</span>
        </button>
      </div>
    </form>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { definePageMeta, useRouter, useRoute } from '#imports'
import { usePortfolioApi } from '~/composables/usePortfolioApi'
import PhotoListField from '~/components/ui/PhotoListField.vue'

definePageMeta({ layout: 'admin', middleware: 'auth' })

const router = useRouter()
const route = useRoute()
const id = route.params.id as string

const { updateMoment, getRecord } = usePortfolioApi()

const form = ref({
  title: '',
  title_en: '',
  location: '',
  category: '',
  date: '',
  description: '',
  description_en: '',
  photos: [] as string[]
})

const saving = ref(false)
const errorMsg = ref('')

onMounted(async () => {
  try {
    fillForm(form.value, await getRecord('moments', id))
  } catch (e) {
    console.error('Erro ao carregar o registro:', e)
    errorMsg.value = 'Não foi possível carregar os dados salvos. Recarregue a página.'
  }
})

async function handleSubmit() {
  saving.value = true
  errorMsg.value = ''

  try {
    const payload: Record<string, any> = { ...form.value }
    Object.keys(payload).forEach(k => { if (payload[k] === '') payload[k] = null })
    await updateMoment(id, payload)
    router.push('/admin/moments')
  } catch (e: any) {
    console.error(e)
    errorMsg.value = e?.data?.detail && typeof e.data.detail === 'string' ? e.data.detail : 'Ocorreu um erro ao salvar as alterações.'
  } finally {
    saving.value = false
  }
}
</script>
