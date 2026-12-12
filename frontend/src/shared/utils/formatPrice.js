export function formatPrice(amount) {
  if (!Number.isSafeInteger(amount) || amount < 0) {
    return 'قیمت نامعتبر'
  }

  return `${new Intl.NumberFormat('fa-IR').format(amount)} تومان`
}