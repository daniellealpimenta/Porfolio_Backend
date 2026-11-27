<template>
  <div class="flex items-center gap-4">
    <img
      v-if="modelValue && !broken"
      :src="fileUrl(modelValue)"
      alt=""
      class="w-14 h-14 rounded-full object-cover border border-border shrink-0"
      @error="broken = true"
    />
    <span
      v-else
      class="w-14 h-14 rounded-full border border-dashed border-border grid place-items-center text-xs text-muted shrink-0"
      aria-hidden="true"
    >{{ modelValue ? 'Quebrada' : 'Sem foto' }}</span>

    <div class="flex flex-col gap-2 min-w-0">
      <input
        :id="id"
        type="file"
        accept="image/jpeg,image/png,image/webp,image/gif"
        :disabled="uploading"
        class="w-full bg-background border border-border rounded-xl px-4 py-2 text-text text-body focus:outline-none focus:border-primary transition-colors cursor-pointer file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-primary file:text-background hover:file:bg-primary/80 disabled:opacity-50"
        @change="onPick"
      />
      <div class="flex items-center gap-4 text-xs">
        <span v-if="uploading" class="text-muted" role="status">Enviando...</span>
        <span v-else-if="error" class="text-error" role="alert">{{ error }}</span>
        <span v-else-if="modelValue && broken" class="text-error">O link desta foto não abre mais. Envie a imagem de novo.</span>
        <button v-if="modelValue && !uploading" type="button" class="text-error hover:underline" @click="emit('update:modelValue', '')">Remover foto</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { usePortfolioApi } from '~/composables/usePortfolioApi'
import { useFileUrl } from '~/composables/useFileUrl'

// Envia a foto na hora em que é escolhida e devolve o caminho /files/... salvo no banco.
// Links externos (ex: foto do LinkedIn) expiram; o arquivo no banco não.
const props = defineProps<{ modelValue: string; id?: string }>()
const emit = defineEmits<{ 'update:modelValue': [value: string] }>()

const { uploadFile } = usePortfolioApi()
const fileUrl = useFileUrl()
const uploading = ref(false)
const error = ref('')
const broken = ref(false)

watch(() => props.modelValue, () => { broken.value = false })

async function onPick(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return
  uploading.value = true
  error.value = ''
  try {
    emit('update:modelValue', await uploadFile(file, 'avatars'))
  } catch (e: any) {
    error.value = e?.message || 'Não foi possível enviar a foto.'
  } finally {
    uploading.value = false
    input.value = ''
  }
}
</script>
