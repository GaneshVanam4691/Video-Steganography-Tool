import gradio as gr
from cryptography.fernet import Fernet
import hashlib
import base64

# --- Helper Function: Turn a password into a secure key ---
def generate_key(password):
    # Hashes the password to create a secure 32-byte key required for encryption
    digest = hashlib.sha256(password.encode()).digest()
    return base64.urlsafe_b64encode(digest)

# --- Core Function 1: Hide Data ---
def hide_data(video_file, secret_text, password):
    if not video_file or not secret_text or not password:
        return None, "⚠️ Please provide a video, a secret message, and a password."

    try:
        # 1. Generate the key and encrypt the message
        key = generate_key(password)
        f = Fernet(key)
        encrypted_message = f.encrypt(secret_text.encode())

        # 2. Read the original video's data
        with open(video_file.name, "rb") as file:
            video_data = file.read()

        # 3. Create a new file combining the video + a secret marker + the encrypted message
        output_filename = "secret_video.mp4"
        separator = b"|||STEGO|||"

        with open(output_filename, "wb") as file:
            file.write(video_data)
            file.write(separator)
            file.write(encrypted_message)

        return output_filename, "✅ Message hidden successfully! Download your new video."
    except Exception as e:
        return None, f"❌ An error occurred: {str(e)}"

# --- Core Function 2: Extract Data ---
def extract_data(video_file, password):
    if not video_file or not password:
        return "⚠️ Please provide the video and the password."

    try:
        # 1. Read the uploaded video file
        with open(video_file.name, "rb") as file:
            video_data = file.read()

        # 2. Look for our hidden marker
        separator = b"|||STEGO|||"
        if separator not in video_data:
            return "❌ No hidden message found in this video!"

        # 3. Split the file to isolate the encrypted part at the end
        _, encrypted_message = video_data.split(separator, 1)

        # 4. Generate the key from the user's password and decrypt
        key = generate_key(password)
        f = Fernet(key)
        decrypted_message = f.decrypt(encrypted_message).decode()

        return f"🔓 Hidden Message Revealed:\n\n{decrypted_message}"

    except Exception:
        return "❌ Decryption failed. You either entered the wrong password, or the file is corrupted."

# --- The Web UI (Gradio) ---
# This block creates a beautiful interface automatically
with gr.Blocks(theme=gr.themes.Soft()) as app:
    gr.Markdown("# 🕵️ Video Steganography Tool")
    gr.Markdown("Hide encrypted messages inside video files without corrupting the video!")

    with gr.Tab("🔒 Hide a Message"):
        with gr.Row():
            with gr.Column():
                input_video = gr.File(label="Upload Original Video (MP4)")
                secret_msg = gr.Textbox(label="Secret Message to Hide", lines=3)
                hide_pass = gr.Textbox(label="Create a Password", type="password")
                hide_btn = gr.Button("Hide Message in Video", variant="primary")
            with gr.Column():
                output_video = gr.File(label="Download Your Secret Video")
                hide_status = gr.Textbox(label="Status")

        # Connect the button to the Python function
        hide_btn.click(hide_data, inputs=[input_video, secret_msg, hide_pass], outputs=[output_video, hide_status])

    with gr.Tab("🔓 Extract a Message"):
        with gr.Row():
            with gr.Column():
                extract_video = gr.File(label="Upload the Secret Video")
                extract_pass = gr.Textbox(label="Enter Password", type="password")
                extract_btn = gr.Button("Extract Message", variant="primary")
            with gr.Column():
                extracted_msg = gr.Textbox(label="The Revealed Message", lines=5)

        # Connect the button to the Python function
        extract_btn.click(extract_data, inputs=[extract_video, extract_pass], outputs=[extracted_msg])

# Start the application
if __name__ == "__main__":
    app.launch()