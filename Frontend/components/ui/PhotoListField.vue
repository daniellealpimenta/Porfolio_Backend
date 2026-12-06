<template>
  <div class="space-y-3">
    <ul v-if="modelValue.length" class="grid grid-cols-3 sm:grid-cols-4 gap-3">
      <li v-for="(photo, i) in modelValue" :key="photo" class="relative group">
        <img :src="fileUrl(photo)" alt="" class="w-full aspect-square rounded-xl object-cover border border-border" />
        <span v-if="i === 0" class="absolute top-1.5 left-1.5 rounded-full bg-primary text-background text-[10px] font-semibold px-2 py-0.5">Capa</span>
        <div class="absolute inset-x-1.5 bottom-1.5 flex justify-between gap-1">
          <button type="button" class="photo-action" :disabled="i === 0" aria-label="Mover para a esquerda" @click="move(i, -1)">‹</button>
          <button type="button" class="photo-action text-error" aria-label="Remover foto" @click="remove(i)">✕</button>
          <button type="button" class="photo-action" :disabled="i === modelValue.length - 1" aria-label="Mover para a direita" @click="move(i, 1)">›</button>
        </div>
      </li>
    </ul>

    <input
      :id="id"
      type="file"
      multiple
      accept="image/jpeg,image/png,image/webp,image/gif"
      :disabled="uploading || modelValue.length >= max"
      class="w-full bg-background border border-border rounded-xl px-4 py-2 text-text text-body focus:outline-none focus:border-primary transition-colors cursor-pointer file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-primary file:text-background hover:file:bg-primary/80 disabled:opacity-50"
      @change="onPick"
    />
    <p class="text-xs">
      <span v-if="uploading" class="text-muted" role="status">Enviando {{ progress }}...</span>
      <span v-else-if="error" class="text-error" role="alert">{{ error }}</span>
      <span v-else class="text-muted">{{ modelValue.length }}/{{ max }} fotos. A primeira é a capa; use as setas para reordenar.</span>
    </p>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { usePortfolioApi } from '~/composables/usePortfolioApi'
import { useFileUrl } from '~/composables/useFileUrl'

// Lista de fotos enviadas na hora em que são escolhidas (caminhos /files/... no banco).
const props = withDefaults(defineProps<{ modelValue: string[]; id?: string; max?: number }>(), { max: 12 })
const emit = defineEmits<{ 'update:modelValue': [value: string[]] }>()

const { uploadFile } = usePortfolioApi()
const fileUrl = useFileUrl()
const uploading = ref(false)
const progress = ref('')
const error = ref('')

async function onPick(event: Event) {
  const input = event.target as HTMLInputElement
  const files = Array.from(input.files || []).slice(0, props.max - props.modelValue.length)
  if (!files.length) return
  uploading.value = true
  error.value = ''
  const list = [...props.modelValue]
  try {
    for (const [i, file] of files.entries()) {
      progress.value = `${i + 1}/${files.length}`
      list.push(await uploadFile(file, 'photos'))
      emit('update:modelValue', [...list])
    }
  } catch (e: any) {
    error.value = e?.message || 'Não foi possível enviar a foto.'
  } finally {
    uploading.value = false
    input.value = ''
  }
}

function move(i: number, dir: 1 | -1) {
  const list = [...props.modelValue]
  ;[list[i], list[i + dir]] = [list[i + dir], list[i]]
  emit('update:modelValue', list)
}

function remove(i: number) {
  emit('update:modelValue', props.modelValue.filter((_, j) => j !== i))
}
</script>

<style scoped>
.photo-action {
  display: grid;
  place-items: center;
  width: 1.75rem;
  height: 1.75rem;
  border-radius: 9999px;
  background: var(--color-background);
  border: 1px solid var(--color-border);
  font-size: 0.875rem;
  line-height: 1;
}
.photo-action:disabled {
  opacity: 0.35;
}
</style>
