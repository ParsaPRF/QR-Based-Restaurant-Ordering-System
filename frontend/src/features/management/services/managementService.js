import { authenticatedFetch } from '../../authentication/services/authService.js'

export async function getManagementDashboard() {
  const response = await authenticatedFetch('/management/dashboard/')
  const data = await response.json().catch(() => ({}))

  if (!response.ok) {
    const error = new Error(
      data.detail || 'دریافت اطلاعات داشبورد ناموفق بود.',
    )
    error.status = response.status
    throw error
  }

  return data
}
