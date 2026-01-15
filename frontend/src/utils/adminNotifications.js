import { ref } from 'vue'

// Shared reactive state for all admin notifications
const toasts = ref([])
let toastIdSeq = 1

const confirmState = ref({
  open: false,
  title: 'Konfirmasi',
  message: '',
  okText: 'Ya',
  cancelText: 'Batal'
})

let confirmResolver = null

const toastIcon = (type) => {
  const icons = { success: '✓', error: '✕', warning: '⚠', info: 'ℹ' }
  return icons[type] || icons.info
}

const removeToast = (id) => {
  toasts.value = toasts.value.filter(t => t.id !== id)
}

const notify = (payload) => {
  const type = payload?.type || 'info'
  const title =
    payload?.title ||
    (type === 'success' ? 'Berhasil' : type === 'error' ? 'Gagal' : type === 'warning' ? 'Peringatan' : 'Info')
  const message = payload?.message || ''
  const timeout = typeof payload?.timeout === 'number' ? payload.timeout : 3500

  const id = toastIdSeq++
  toasts.value.push({ id, type, title, message })

  if (timeout > 0) {
    window.setTimeout(() => removeToast(id), timeout)
  }
}

const confirmDialog = (payload) => {
  return new Promise((resolve) => {
    confirmResolver = resolve
    confirmState.value = {
      open: true,
      title: payload?.title || 'Konfirmasi',
      message: payload?.message || 'Apakah Anda yakin?',
      okText: payload?.okText || 'Ya',
      cancelText: payload?.cancelText || 'Batal'
    }
  })
}

const resolveConfirm = (result) => {
  if (typeof confirmResolver === 'function') {
    confirmResolver(!!result)
  }
  confirmResolver = null
  confirmState.value = {
    ...confirmState.value,
    open: false
  }
}

export function useAdminNotifications() {
  return {
    // state
    toasts,
    confirmState,
    // actions
    notify,
    confirmDialog,
    resolveConfirm,
    removeToast,
    toastIcon
  }
}

