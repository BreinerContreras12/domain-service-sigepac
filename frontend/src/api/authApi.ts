import { peticion } from './http'

/** Contrato de AuthCore: POST /api/auth/login  { username, password }  ->  { token } */
export interface LoginRequest {
  username: string
  password: string
}

export interface LoginResponse {
  token: string
}

export const authApi = {
  login: (datos: LoginRequest) => peticion<LoginResponse>('POST', '/api/auth/login', datos),
}
