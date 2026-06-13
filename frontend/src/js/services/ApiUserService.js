const ApiUsersService = {
    apiBase: 'https://campus-hup-api--ahmedarafa20044.replit.app/api/v1/users/',

    async getAll() {
        const response = await fetch(this.apiBase, {
            headers: { 'Authorization': `Bearer ${window.CampusAuth.getSession()?.accessToken}` }
        });
        return await response.json();
    },

    async create(userData) {
        const response = await fetch(this.apiBase, {
            method: 'POST',
            headers: { 
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${window.CampusAuth.getSession()?.accessToken}`
            },
            body: JSON.stringify(userData)
        });
        return await response.json();
    }
};

window.ApiUsersService = ApiUsersService;