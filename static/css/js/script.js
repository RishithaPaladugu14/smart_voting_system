// Utility functions for the voting system
document.addEventListener('DOMContentLoaded', function() {
    // Auto-format Aadhaar number input
    const aadhaarInput = document.getElementById('aadhaar_no');
    if (aadhaarInput) {
        aadhaarInput.addEventListener('input', function(e) {
            let value = e.target.value.replace(/\D/g, '');
            if (value.length > 12) {
                value = value.substring(0, 12);
            }
            e.target.value = value;
        });
    }

    // Auto-format Voter ID input
    const voterIdInput = document.getElementById('voter_id_no');
    if (voterIdInput) {
        voterIdInput.addEventListener('input', function(e) {
            let value = e.target.value.toUpperCase();
            if (value.length > 10) {
                value = value.substring(0, 10);
            }
            e.target.value = value;
        });
    }

    // OTP input auto-tab (if multiple inputs)
    const otpInputs = document.querySelectorAll('.otp-digit');
    if (otpInputs.length > 0) {
        otpInputs.forEach((input, index) => {
            input.addEventListener('input', function(e) {
                if (e.target.value.length === 1 && index < otpInputs.length - 1) {
                    otpInputs[index + 1].focus();
                }
            });
            
            input.addEventListener('keydown', function(e) {
                if (e.key === 'Backspace' && e.target.value === '' && index > 0) {
                    otpInputs[index - 1].focus();
                }
            });
        });
    }

    // Candidate selection enhancement
    const candidateCards = document.querySelectorAll('.candidate-card');
    candidateCards.forEach(card => {
        card.addEventListener('click', function() {
            const radio = this.querySelector('input[type="radio"]');
            if (radio) {
                radio.checked = true;
                // Remove active class from all cards
                candidateCards.forEach(c => c.classList.remove('border-primary'));
                // Add active class to selected card
                this.classList.add('border-primary');
            }
        });
    });

    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
});

// Face recognition simulation
function simulateFaceRecognition() {
    return new Promise((resolve) => {
        setTimeout(() => {
            // In real implementation, this would process the face image
            // and compare with stored encodings
            const success = Math.random() > 0.2; // 80% success rate for demo
            resolve(success);
        }, 3000);
    });
}