export function formatPrice(amount) {
  const normalizedAmount =
    typeof amount === 'string' ? amount.trim() : amount

  if (
    normalizedAmount === '' ||
    typeof normalizedAmount === 'boolean' ||
    normalizedAmount === null ||
    normalizedAmount === undefined
  ) {
    return 'قیمت نامعتبر'
  }

  const numericAmount =
    typeof normalizedAmount === 'number'
      ? normalizedAmount
      : Number(normalizedAmount)

  if (!Number.isSafeInteger(numericAmount) || numericAmount < 0) {
    return 'قیمت نامعتبر'
  }

  return `${new Intl.NumberFormat('fa-IR').format(numericAmount)} تومان`
}