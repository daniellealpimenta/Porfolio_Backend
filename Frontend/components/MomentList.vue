<template>
  <div>
    <ol class="flex flex-col divide-y divide-divider">
      <li
        v-for="(moment, mi) in moments"
        :key="moment.id"
        class="grid gap-8 py-12 first:pt-0 last:pb-0 md:grid-cols-[minmax(0,2fr)_minmax(0,3fr)] md:gap-14 md:items-start"
        data-reveal
      >
        <!-- Texto; nas linhas pares (desktop) ele vai pro outro lado, pra dar ritmo -->
        <div class="flex flex-col gap-3 md:sticky md:top-28" :class="mi % 2 ? 'md:order-2' : ''">
          <p v-if="moment.category || moment.date || moment.location" class="eyebrow tabular-nums flex-wrap">
            <span v-if="moment.category" class="chip text-primary border-primary">{{ t(CATEGORY_KEYS[moment.category]) }}</span>
            <template v-if="moment.date">{{ formatDate(moment.date) }}</template>
            <template v-if="moment.date && moment.location"> · </template>
            <template v-if="moment.location">{{ moment.location }}</template>
          </p>
          <h3 class="title-section text-balance">{{ moment.title }}</h3>
          <p v-if="moment.description" class="text-muted leading-relaxed whitespace-pre-line max-w-prose">{{ moment.description }}</p>
        </div>

        <!-- Mosaico: a primeira foto é a capa; até duas miniaturas embaixo -->
        <div v-if="moment.photos.length" class="grid grid-cols-2 gap-2 md:gap-3">
          <button
            v-for="(photo, pi) in moment.photos.slice(0, 3)"
            :key="photo"
            type="button"
            class="moment-photo group relative overflow-hidden rounded-md bg-surface border border-divider"
            :class="pi === 0 ? 'col-span-2 aspect-[16/10]' : (moment.photos.length === 2 ? 'col-span-2 aspect-[16/10]' : 'aspect-[4/3]')"
            :aria-label="label(moment, pi)"
            @click="open(moment, pi)"
          >
            <img
              :src="fileUrl(photo)"
              :alt="''"
              loading="lazy"
              decoding="async"
              class="h-full w-full object-cover object-[50%_30%]"
            />
            <span
              v-if="pi === 2 && moment.photos.length > 3"
              class="absolute inset-0 grid place-items-center bg-background/70 text-text small-caps tracking-wide font-semibold"
              aria-hidden="true"
            >{{ t('moments.more').replace('{n}', String(moment.photos.length - 3)) }}</span>
          </button>
        </div>
      </li>
    </ol>

    <!-- Visualizador: <dialog> nativo já prende o foco e fecha com Esc -->
    <dialog
      ref="dialogRef"
      class="moment-viewer m-auto w-full h-full max-w-none max-h-none bg-transparent p-0 backdrop:bg-black/85"
      :aria-label="active?.title"
      @close="active = null"
      @click.self="close"
      @keydown.left.prevent="step(-1)"
      @keydown.right.prevent="step(1)"
    >
      <div v-if="active" class="flex h-full w-full flex-col items-center justify-center gap-4 p-4 md:p-10" @click.self="close">
        <img
          :key="active.photos[index]"
          :src="fileUrl(active.photos[index])"
          :alt="label(active, index)"
          class="viewer-img max-h-[78vh] max-w-full rounded-md object-contain"
        />
        <div class="flex items-center gap-4 text-sm text-white/80">
          <button v-if="active.photos.length > 1" type="button" class="viewer-btn" :aria-label="t('moments.prev')" @click="step(-1)">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m15 18-6-6 6-6" /></svg>
          </button>
          <span class="tabular-nums small-caps tracking-wide" aria-live="polite">{{ active.title }} · {{ index + 1 }}/{{ active.photos.length }}</span>
          <button v-if="active.photos.length > 1" type="button" class="viewer-btn" :aria-label="t('moments.next')" @click="step(1)">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m9 18 6-6-6-6" /></svg>
          </button>
        </div>
        <button type="button" class="viewer-btn absolute top-4 right-4" :aria-label="t('moments.close')" @click="close">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" /></svg>
        </button>
      </div>
    </dialog>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import type { Moment } from '~/composables/usePortfolioApi'
import { useFileUrl } from '~/composables/useFileUrl'
import { useI18n } from '~/composables/useI18n'

defineProps<{ moments: Moment[] }>()

const CATEGORY_KEYS = { trip: 'moments.cat.trip', work: 'moments.cat.work', event: 'moments.cat.event' } as const

const { t, locale } = useI18n()
const fileUrl = useFileUrl()

const dialogRef = ref<HTMLDialogElement | null>(null)
const active = ref<Moment | null>(null)
const index = ref(0)

function formatDate(iso: string) {
  const d = new Date(`${iso.substring(0, 10)}T12:00:00`)
  return isNaN(d.getTime()) ? iso : d.toLocaleDateString(locale.value, { month: 'short', year: 'numeric' })
}

function label(moment: Moment, i: number) {
  return `${moment.title}: ${t('moments.open').replace('{n}', String(i + 1)).replace('{total}', String(moment.photos.length))}`
}

function open(moment: Moment, i: number) {
  active.value = moment
  index.value = i
  dialogRef.value?.showModal()
}

function close() {
  dialogRef.value?.close()
}

function step(dir: 1 | -1) {
  if (!active.value) return
  const total = active.value.photos.length
  index.value = (index.value + dir + total) % total
}
</script>

<style scoped>
.moment-photo img {
  transition: transform var(--dur-slow) var(--ease-out);
}
.moment-photo:hover img,
.moment-photo:focus-visible img {
  transform: scale(1.03);
}
.moment-photo:focus-visible {
  outline: 2px solid var(--color-primary);
  outline-offset: 2px;
}

.viewer-btn {
  display: grid;
  place-items: center;
  width: 2.75rem;
  height: 2.75rem;
  border-radius: 9999px;
  color: #fff;
  background: rgb(255 255 255 / 0.08);
  transition: background var(--dur-fast) var(--ease-out);
}
.viewer-btn:hover,
.viewer-btn:focus-visible {
  background: rgb(255 255 255 / 0.18);
}

.moment-viewer[open] .viewer-img {
  animation: viewer-in var(--dur-base) var(--ease-out);
}
@keyframes viewer-in {
  from { opacity: 0; transform: scale(0.98); }
}

@media (prefers-reduced-motion: reduce) {
  .moment-photo img { transition: none; }
  .moment-photo:hover img { transform: none; }
  .moment-viewer[open] .viewer-img { animation: none; }
}
</style>
