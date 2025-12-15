async function login(username, password) {
    try {
        const formData = new URLSearchParams();
        formData.append('username', username);
        formData.append('password', password);

        const response = await fetch('/token', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: formData
        });

        if (!response.ok) {
            throw new Error('Usuario o contraseña incorrectos');
        }

        const data = await response.json();
        localStorage.setItem('access_token', data.access_token);
        window.location.href = '/dashboard';
    } catch (error) {
        alert(error.message);
    }
}

function logout() {
    localStorage.removeItem('access_token');
    window.location.href = '/';
}

function checkAuth() {
    const token = localStorage.getItem('access_token');
    if (!token && window.location.pathname !== '/') {
        window.location.href = '/';
    }
    if (token && window.location.pathname === '/') {
        window.location.href = '/dashboard';
    }
}
