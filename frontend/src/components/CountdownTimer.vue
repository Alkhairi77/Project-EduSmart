<template>
  <div class="timer" :class="{ danger: remaining <= 60 }">
    <span>{{ formatted }}</span>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, computed } from 'vue'

const props = defineProps({
  durationSeconds: { type: Number, required: true },
  startFrom: { type: Number, default: null }
})
const emit = defineEmits(['tick', 'finish'])

const remaining = ref(props.startFrom ?? props.durationSeconds)
let intervalId = null

const formatted = computed(() => {
  const m = Math.floor(remaining.value / 60)
  const s = remaining.value % 60
  return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
})

onMounted(() => {
  intervalId = setInterval(() => {
    if (remaining.value > 0) {
      remaining.value -= 1
      emit('tick', remaining.value)
    } else {
      clearInterval(intervalId)
      emit('finish')
    }
  }, 1000)
})

onBeforeUnmount(() => {
  if (intervalId) clearInterval(intervalId)
})
</script>

<style scoped>
.timer { 
  font-weight: 700; 
  font-size: 1.5rem;
  text-align: center;
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 8px;
  border: 2px solid #dee2e6;
}
.timer.danger { 
  color: #e74c3c; 
  border-color: #e74c3c;
  background: #fdf2f2;
}
</style>