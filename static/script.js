// static/script.js

// --- Constants and DOM Elements ---
const SESSION_ID = (() => {
    const params = new URLSearchParams(window.location.search);
    let sid = params.get('session_id');
    if (!sid) {
        sid = crypto.randomUUID();
    }
    return sid;
})();

const statusEl = document.getElementById('status');
const llmAudioResponse = document.getElementById('llmAudioResponse');
const chatHistory = document.getElementById('chatHistory');
const recordQueryBtn = document.getElementById('recordQueryBtn');
const recordingAnimation = document.getElementById('recordingAnimation');

let llmMediaRecorder;
let llmRecordedChunks = [];

// --- Event Listeners ---
recordQueryBtn.addEventListener('click', toggleLLMRecording);

// --- Functions ---

/**
 * Adds a new message to the chat history UI.
 * @param {string} sender - 'user' or 'bot'.
 * @param {string} text - The message content.
 */
function addMessageToChat(sender, text) {
    const messageDiv = document.createElement('div');
    messageDiv.classList.add('chat-message', sender === 'user' ? 'user-message' : 'bot-message');
    
    const senderName = sender === 'user' ? 'You' : 'Assistant';
    messageDiv.innerHTML = `<span class="sender">${senderName}</span>${text}`;
    
    chatHistory.appendChild(messageDiv);
    chatHistory.scrollTop = chatHistory.scrollHeight; // Auto-scroll to the bottom
}

/**
 * Sends audio data to the backend agent.
 * @param {object} options - The options for sending data.
 * @param {Blob} [options.fileBlob=null] - The audio blob to send.
 */
async function sendToAgentChat({ fileBlob = null } = {}) {
    updateStatus("Thinking...", "active");

    try {
        const payload = new FormData();
        if (fileBlob) {
            payload.append("file", new File([fileBlob], "query.webm", { type: "audio/webm" }));
        }

        const res = await fetch(`/agent/chat/${SESSION_ID}`, {
            method: "POST",
            body: payload
        });

        if (!res.ok) {
            const errorData = await res.json().catch(() => null);
            const errorMessage = errorData?.detail || `Server error: ${res.status} ${res.statusText}`;
            throw new Error(errorMessage);
        }

        const data = await res.json();

        if (data.transcript) {
            addMessageToChat('user', data.transcript);
        }
        if (data.llm_text) {
            addMessageToChat('bot', data.llm_text);
        }

        if (data.audio_url) {
            llmAudioResponse.src = data.audio_url;
            llmAudioResponse.play().catch(e => console.error("Error playing audio:", e));
            updateStatus("Playing agent response...", "success");
        } else {
            updateStatus("Response received.", "success");
        }

    } catch (err) {
        console.error("Error during agent chat:", err);
        updateStatus(`Error: ${err.message}`, "error");
        
        const friendlyError = "I'm having trouble connecting right now. Please try again later.";
        addMessageToChat('bot', friendlyError);

        // This assumes you have a fallback audio file in your static directory
        llmAudioResponse.src = '/static/fallback-error.mp3'; 
        llmAudioResponse.play().catch(e => console.error("Error playing fallback audio:", e));
    }
}

/**
 * Toggles the recording state.
 */
function toggleLLMRecording() {
    if (llmMediaRecorder && llmMediaRecorder.state === "recording") {
        llmMediaRecorder.stop();
    } else {
        startRecording();
    }
}

/**
 * Starts the audio recording process.
 */
function startRecording() {
    navigator.mediaDevices.getUserMedia({ audio: true })
        .then(stream => {
            llmRecordedChunks = [];
            llmMediaRecorder = new MediaRecorder(stream);

            llmMediaRecorder.ondataavailable = e => llmRecordedChunks.push(e.data);
            
            llmMediaRecorder.onstart = () => setRecordButtonState(true);

            llmMediaRecorder.onstop = async () => {
                setRecordButtonState(false);
                const blob = new Blob(llmRecordedChunks, { type: 'audio/webm' });
                await sendToAgentChat({ fileBlob: blob });
                stream.getTracks().forEach(t => t.stop()); // Stop the microphone track
            };

            llmMediaRecorder.start();
        })
        .catch(err => {
            console.error("Microphone error:", err);
            updateStatus("Microphone access denied. Please allow access in browser settings.", "error");
        });
}

/**
 * Updates the status message display.
 * @param {string} message - The message to display.
 * @param {string} type - 'active', 'success', 'error', or ''.
 */
function updateStatus(message, type) {
    statusEl.textContent = message;
    statusEl.className = type ? `status-${type}` : '';

    // Reset status after a delay for non-active messages
    if (type !== 'active') {
        setTimeout(() => {
            statusEl.textContent = 'Welcome! Press the microphone to begin.';
            statusEl.className = '';
        }, 5000);
    }
}

/**
 * Updates the UI of the record button based on recording state.
 * @param {boolean} isRecording - True if recording is active.
 */
function setRecordButtonState(isRecording) {
    const icon = recordQueryBtn.querySelector('i');
    if (isRecording) {
        recordQueryBtn.classList.add('is-recording');
        icon.className = 'fas fa-stop';
        recordingAnimation.classList.remove('hidden');
        updateStatus("Recording...", "active");
    } else {
        recordQueryBtn.classList.remove('is-recording');
        icon.className = 'fas fa-microphone';
        recordingAnimation.classList.add('hidden');
        updateStatus("Recording stopped.", "");
    }
}