export function getRoleHomePath(role: string | undefined): string {
  if (role === 'student' || role === 'faculty') {
    return '/profile';
  }
  if (role === 'admin') {
    return '/admin';
  }
  return '/login';
}
