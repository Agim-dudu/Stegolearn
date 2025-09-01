function hideFlashMessages() {
    const flashMessages = document.getElementById('flash-messages');
    if (flashMessages) {
        setTimeout(() => {
            flashMessages.style.opacity = 0;
            setTimeout(() => {
                flashMessages.style.display = 'none';
            }, 1000); // Match this duration with the transition duration below
        }, 5000); // Display flash messages for 3 seconds
    }
}

// Call the function to hide flash messages
hideFlashMessages();