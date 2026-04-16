import { parseApi } from '@/domain/parse';
import { authResponseSchema, type AuthResponse } from '@/domain/schemas/auth.schema';

import api from './api';

export interface LoginBody {
  email: string;
  password: string;
}

export interface RegisterBody {
  email: string;
  password: string;
  nombre: string;
}

export async function login(body: LoginBody): Promise<AuthResponse> {
  const { data } = await api.post<unknown>('/api/auth/login', body);
  return parseApi(authResponseSchema, data, 'POST /api/auth/login');
}

export async function register(body: RegisterBody): Promise<AuthResponse> {
  const { data } = await api.post<unknown>('/api/auth/register', body);
  return parseApi(authResponseSchema, data, 'POST /api/auth/register');
}
