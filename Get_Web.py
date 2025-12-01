import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import requests
from bs4 import BeautifulSoup
import os
from urllib.parse import urljoin, urlparse
import threading

def fetch_website_content(url):
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
        }
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        response.encoding = response.apparent_encoding  # Fix encoding issues

        soup = BeautifulSoup(response.text, 'html.parser')

        # Remove script and style elements
        for script in soup(["script", "style", "header", "footer", "nav", "aside"]):
            script.decompose()

        # Get text content
        text = soup.get_text(separator='\n')

        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)

        return text, response.url
    except Exception as e:
        return None, str(e)

def save_to_file(content, original_url, final_url):
    # Create a safe filename
    domain = urlparse(final_url).netloc.replace("www.", "")
    filename = f"{domain}_content.txt"
    filepath = os.path.join(os.getcwd(), filename)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(f"Original URL: {original_url}\n")
        f.write(f"Fetched URL : {final_url}\n")
        f.write(f"Fetched on  : {tk.StringVar().get()} ({__file__})\n")
        f.write("="*80 + "\n\n")
        f.write(content)

    return filepath

def start_scraping():
    url = entry_url.get().strip()
    if not url:
        messagebox.showwarning("Input Error", "Please enter a URL!")
        return

    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    # Disable button and show loading
    btn_go.config(state="disabled", text="Fetching...")
    text_output.delete(1.0, tk.END)
    text_output.insert(tk.END, "Fetching content, please wait...\n")

    def thread_task():
        content, result_url = fetch_website_content(url)

        def update_gui():
            btn_go.config(state="normal", text="Go")
            text_output.delete(1.0, tk.END)
            if content is None:
                text_output.insert(tk.END, f"Error: {result_url}")
                messagebox.showerror("Error", f"Failed to fetch website:\n{result_url}")
            else:
                text_output.insert(tk.END, content[:5000])  # Show first 5000 chars
                if len(content) > 5000:
                    text_output.insert(tk.END, "\n\n... (truncated, see saved file for full content)")

                filepath = save_to_file(content, url, result_url)
                text_output.insert(tk.END, f"\n\nFull content saved to:\n{filepath}")
                messagebox.showinfo("Success", f"Content saved to:\n{filepath}")

        # Switch back to main thread for GUI updates
        root.after(0, update_gui)

    # Run in background thread to prevent GUI freeze
    threading.Thread(target=thread_task, daemon=True).start()

# === GUI Setup ===
root = tk.Tk()
root.title("Website to Text Converter")
root.geometry("800x600")
root.minsize(700, 500)

# Top frame
frame_top = ttk.Frame(root, padding="10")
frame_top.pack(fill=tk.X)

ttk.Label(frame_top, text="Enter URL:", font=("Segoe UI", 10)).pack(side=tk.LEFT)
entry_url = ttk.Entry(frame_top, font=("Segoe UI", 11))
entry_url.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0))
entry_url.focus()

btn_go = ttk.Button(frame_top, text="Go", command=start_scraping)
btn_go.pack(side=tk.RIGHT)

# Output area
text_output = scrolledtext.ScrolledText(root, wrap=tk.WORD, font=("Consolas", 10), bg="#f8f8f8")
text_output.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0,10))

# Footer
footer = ttk.Label(root, text="Fetches visible text from a website and saves it to a .txt file", foreground="gray")
footer.pack(pady=(0,10))

# Start GUI
root.mainloop()