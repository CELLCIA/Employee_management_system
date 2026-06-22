// Modal Logic
function openModal(id) {
    document.getElementById(id).classList.remove('hidden');
    document.getElementById(id).classList.add('flex');
}

function closeModal(id) {
    document.getElementById(id).classList.add('hidden');
    document.getElementById(id).classList.remove('flex');
}

// Role Selection Logic for Registration
document.addEventListener('DOMContentLoaded', () => {
    const roleSelect = document.getElementById('role_id');
    const authIdContainer = document.getElementById('auth_id_container');
    const authIdLabel = document.getElementById('auth_id_label');
    
    if (roleSelect) {
        roleSelect.addEventListener('change', function() {
            const roleName = this.options[this.selectedIndex].text;
            if (roleName !== 'Select Role') {
                authIdContainer.classList.remove('hidden');
                authIdLabel.innerText = `${roleName} ID REQUIRED`;
            } else {
                authIdContainer.classList.add('hidden');
            }
        });
    }

    // Password Toggle
    const togglePwd = document.getElementById('toggle_pwd');
    if(togglePwd) {
        togglePwd.addEventListener('click', function() {
            const pwd = document.getElementById('password');
            const icon = this.querySelector('i');
            if(pwd.type === 'password') {
                pwd.type = 'text';
                icon.classList.replace('fa-eye', 'fa-eye-slash');
            } else {
                pwd.type = 'password';
                icon.classList.replace('fa-eye-slash', 'fa-eye');
            }
        });
    }

    // Auto-dismiss alerts
    setTimeout(() => {
        const alerts = document.querySelectorAll('.alert-box');
        alerts.forEach(alert => alert.style.display = 'none');
    }, 4000);
});