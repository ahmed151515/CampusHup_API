// frontend/src/lib/jwtUtils.ts

interface JwtPayload {
  college_id: string;
  role: 'student' | 'faculty' | 'admin';
  first_name: string;
  last_name: string;
  exp: number;
  iat: number;
}

export function decodeJwtPayload(token: string): JwtPayload | null {
  try {
    const base64Url = token.split('.')[1];
    const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/');
    const json = atob(base64);
    return JSON.parse(json) as JwtPayload;
  } catch (err) {
    console.error('Failed to decode JWT payload:', err);
    return null;
  }
}
