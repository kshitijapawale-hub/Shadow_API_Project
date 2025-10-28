// Simple authentication utility with predefined credentials
const ADMIN_CREDENTIALS = {
  username: "admin",
  password: "greenleaf2025",
}

export const validateCredentials = (username: string, password: string): boolean => {
  return username === ADMIN_CREDENTIALS.username && password === ADMIN_CREDENTIALS.password
}

export const setAuthToken = (token: string): void => {
  if (typeof window !== "undefined") {
    localStorage.setItem("admin_auth_token", token)
  }
}

export const getAuthToken = (): string | null => {
  if (typeof window !== "undefined") {
    return localStorage.getItem("admin_auth_token")
  }
  return null
}

export const clearAuthToken = (): void => {
  if (typeof window !== "undefined") {
    localStorage.removeItem("admin_auth_token")
  }
}

export const isAuthenticated = (): boolean => {
  return getAuthToken() === "authenticated"
}
