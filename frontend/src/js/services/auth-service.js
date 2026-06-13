/**
 * Authentication facade — swap localStorage for API tokens when backend exists.
 */
const AuthService = {
  login(username, password, role) {
    if (!window.UsersService) {
      return { ok: false, errors: ['User service is not loaded.'] };
    }
    return UsersService.authenticate(username, password, role);
  },

  buildSession(user, remember = false) {
    return {
      userId: user.id,
      role: user.role,
      username: user.username,
      displayName: user.displayName,
      loggedIn: true,
      remember
    };
  }
};

window.AuthService = AuthService;
