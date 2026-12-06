<template>
  <div class="max-w-2xl">
    <div class="mb-6 flex items-center gap-4">
      <NuxtLink to="/admin/traits" class="w-10 h-10 rounded-full bg-surface border border-border flex items-center justify-center text-muted hover:text-text hover:bg-background transition-colors">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="19" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/></svg>
      </NuxtLink>
      <h1 class="text-h2 m-0 text-text">Editar Valor ou Hobby</h1>
    </div>

    <form @submit.prevent="handleSubmit" class="bg-surface border border-border rounded-2xl p-6 space-y-6">
      <div class="grid gap-6 sm:grid-cols-2">
        <div>
          <label for="t-kind" class="block text-meta text-xs text-muted mb-2">Tipo *</label>
          <select id="t-kind" v-model="form.kind" required class="w-full bg-background border border-border rounded-xl px-4 py-3 text-text text-body focus:outline-none focus:border-primary transition-colors">
            <option value="value">Valor</option>
            <option value="hobby">Hobby</option>
          </select>
        </div>
        <div>
          <label for="t-position" class="block text-meta text-xs text-muted mb-2">Ordem na órbita</label>
          <input id="t-position" v-model.number="form.position" type="number" min="0" class="w-full bg-background border border-border rounded-xl px-4 py-3 text-text text-body focus:outline-none focus:border-primary transition-colors">
        </div>
      </div>

      <div class="grid gap-6 sm:grid-cols-2">
        <div>
          <label for="t-title" class="block text-meta text-xs text-muted mb-2">Título *</label>
          <input id="t-title" v-model="form.title" type="text" required maxlength="40" placeholder="Colaboração" class="w-full bg-background border border-border rounded-xl px-4 py-3 text-text text-body focus:outline-none focus:border-primary transition-colors">
        </div>
        <div>
          <label for="t-title-en" class="block text-meta text-xs text-muted mb-2">Título em inglês (opcional)</label>
          <input id="t-title-en" v-model="form.title_en" type="text" maxlength="40" placeholder="Collaboration" class="w-full bg-background border border-border rounded-xl px-4 py-3 text-text text-body focus:outline-none focus:border-primary transition-colors">
        </div>
      </div>

      <div>
        <label for="t-desc" class="block text-meta text-xs text-muted mb-2">Descrição (aparece ao clicar)</label>
        <textarea id="t-desc" v-model="form.description" rows="3" maxlength="400" class="w-full bg-background border border-border rounded-xl px-4 py-3 text-text text-body focus:outline-none focus:border-primary transition-colors"></textarea>
      </div>
      <div>
        <label for="t-desc-en" class="block text-meta text-xs text-muted mb-2">Descrição em inglês (opcional)</label>
        <textarea id="t-desc-en" v-model="form.description_en" rows="3" maxlength="400" class="w-full bg-background border border-border rounded-xl px-4 py-3 text-text text-body focus:outline-none focus:border-primary transition-colors"></textarea>
      </div>

      <div>
        <label class="block text-meta text-xs text-muted mb-2">Ícone</label>
        <IconPicker v-model="form.icon" />
        <p class="text-xs text-muted mt-1.5">Títulos curtos (uma ou duas palavras) cabem melhor na órbita.</p>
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
import IconPicker from '~/components/ui/IconPicker.vue'

definePageMeta({ layout: 'admin', middleware: 'auth' })

const router = useRouter()
const route = useRoute()
const id = route.params.id as string

const { updateTrait, getRecord } = usePortfolioApi()

const form = ref({
  kind: 'value',
  title: '',
  title_en: '',
  description: '',
  description_en: '',
  icon: '',
  position: 0
})

const saving = ref(false)
const errorMsg = ref('')

onMounted(async () => {
  try {
    fillForm(form.value, await getRecord('traits', id))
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
    await updateTrait(id, payload)
    router.push('/admin/traits')
  } catch (e: any) {
    console.error(e)
    errorMsg.value = 'Ocorreu um erro ao salvar as alterações.'
  } finally {
    saving.value = false
  }
}
</script>
