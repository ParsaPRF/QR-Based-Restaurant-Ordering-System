const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ||
  '/api/v1'
).replace(/\/+$/, '')

export async function getPublicRestaurantInfo() {
  let response

  try {
    response = await fetch(`${API_BASE_URL}/restaurant/public-info/`, {
      headers: {
        Accept: 'application/json',
      },
    })
  } catch {
    throw new Error('ارتباط با سرور برقرار نشد. وضعیت Backend را بررسی کن.')
  }

  if (!response.ok) {
    throw new Error(
      `دریافت اطلاعات رستوران ناموفق بود. کد خطا: ${response.status}`,
    )
  }

  return response.json()
}
