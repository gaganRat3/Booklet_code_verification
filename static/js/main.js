// main.js - Handles UI logic for code verification and participant details screens

document.addEventListener('DOMContentLoaded', function() {
    // Autofocus and numeric input enforcement for code input
    var codeInput = document.getElementById('code-input');
    if (codeInput) {
        codeInput.focus();
        codeInput.addEventListener('input', function(e) {
            this.value = this.value.replace(/\D/g, '').slice(0, 5);
        });
    }

    // AJAX for code verification form
    var codeForm = document.getElementById('code-form');
    if (codeForm) {
        codeForm.addEventListener('submit', function(e) {
            e.preventDefault();
            var code = codeInput.value;
            var errorArea = document.getElementById('error-area');
            errorArea.textContent = '';
            fetch('', {
                method: 'POST',
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                    'X-CSRFToken': getCSRFToken(),
                    'Content-Type': 'application/x-www-form-urlencoded',
                },
                body: 'code=' + encodeURIComponent(code)
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // Show participant details screen (simulate page switch)
                    showParticipantDetails(data, code);
                } else {
                    errorArea.textContent = data.error || 'Error';
                }
            })
            .catch(() => {
                errorArea.textContent = 'Server error';
            });
        });
    }

    // AJAX for Mark as Taken
    var takeForm = document.getElementById('take-form');
    if (takeForm) {
        takeForm.addEventListener('submit', function(e) {
            e.preventDefault();
            var btn = takeForm.querySelector('button[type="submit"]');
            var takenByInput = document.getElementById('taken-by');
            var code = document.getElementById('participant-code') ? document.getElementById('participant-code').value : '';
            var successArea = document.getElementById('success-area');
            btn.disabled = true;
            btn.textContent = 'Processing...';
            fetch('details/', {
                method: 'POST',
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                    'X-CSRFToken': getCSRFToken(),
                    'Content-Type': 'application/x-www-form-urlencoded',
                },
                body: 'code=' + encodeURIComponent(code) + '&taken_by=' + encodeURIComponent(takenByInput.value)
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    successArea.style.display = 'block';
                    successArea.innerHTML = '✅ Booklet successfully issued<br>Taken By: ' + data.taken_by + '<br>Timestamp: ' + data.taken_at;
                    btn.style.display = 'none';
                    takenByInput.disabled = true;
                } else {
                    successArea.style.display = 'block';
                    successArea.innerHTML = '<span style="color:#d32f2f">' + (data.error || 'Error') + '</span>';
                    btn.disabled = false;
                    btn.textContent = 'Mark Booklet as Taken';
                }
            })
            .catch(() => {
                successArea.style.display = 'block';
                successArea.innerHTML = '<span style="color:#d32f2f">Server error</span>';
                btn.disabled = false;
                btn.textContent = 'Mark Booklet as Taken';
            });
        });
    }

    // Helper: Get CSRF token from cookie
    function getCSRFToken() {
        var name = 'csrftoken';
        var cookies = document.cookie.split(';');
        for (var i = 0; i < cookies.length; i++) {
            var c = cookies[i].trim();
            if (c.startsWith(name + '=')) {
                return c.substring(name.length + 1);
            }
        }
        return '';
    }

    // Helper: Show participant details (simulate page switch)
    function showParticipantDetails(data, code) {
        var card = document.querySelector('.card');
        card.innerHTML = `
            <h2 class="heading">Participant Details</h2>
            <div class="details">
                <div><strong>Name:</strong> <span id="participant-name">${data.user_name}</span></div>
                <div><strong>Mobile:</strong> <span id="participant-mobile">${data.mobile}</span></div>
                <div><strong>City:</strong> <span id="participant-city">${data.city}</span></div>
                <div><strong>Status:</strong> <span id="code-status" class="status-green">🟢 Booklet Not Taken</span></div>
            </div>
            <form id="take-form">
                <input type="hidden" id="participant-code" value="${code}">
                <label for="taken-by">Name of person taking booklet</label>
                <input type="text" id="taken-by" name="taken_by" required class="taken-by-input">
                <button type="submit" class="btn btn-success">Mark Booklet as Taken</button>
            </form>
            <div id="success-area" class="success-area" style="display:none;"></div>
        `;
        // Re-bind AJAX for new form
        var takeForm = document.getElementById('take-form');
        if (takeForm) {
            takeForm.addEventListener('submit', function(e) {
                e.preventDefault();
                var btn = takeForm.querySelector('button[type="submit"]');
                var takenByInput = document.getElementById('taken-by');
                var code = document.getElementById('participant-code').value;
                var successArea = document.getElementById('success-area');
                btn.disabled = true;
                btn.textContent = 'Processing...';
                fetch('details/', {
                    method: 'POST',
                    headers: {
                        'X-Requested-With': 'XMLHttpRequest',
                        'X-CSRFToken': getCSRFToken(),
                        'Content-Type': 'application/x-www-form-urlencoded',
                    },
                    body: 'code=' + encodeURIComponent(code) + '&taken_by=' + encodeURIComponent(takenByInput.value)
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        successArea.style.display = 'block';
                        successArea.innerHTML = '✅ Booklet is taken by <strong>' + data.taken_by + '</strong>. Redirecting to verification page...';
                        btn.style.display = 'none';
                        takenByInput.disabled = true;
                        setTimeout(function() {
                            window.location.href = '';
                        }, 4000);
                    } else {
                        successArea.style.display = 'block';
                        successArea.innerHTML = '<span style="color:#d32f2f">' + (data.error || 'Error') + '</span>';
                        btn.disabled = false;
                        btn.textContent = 'Mark Booklet as Taken';
                    }
                })
                .catch(() => {
                    successArea.style.display = 'block';
                    successArea.innerHTML = '<span style="color:#d32f2f">Server error</span>';
                    btn.disabled = false;
                    btn.textContent = 'Mark Booklet as Taken';
                });
            });
        }
    }
});
