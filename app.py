import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
from textblob import TextBlob
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ==========================================
# DATASET & LOGIC
# ==========================================

sample_reviews = {
    "Review": [
        "The food was amazing and service was excellent",
        "Very bad experience, the food was cold",
        "Loved the ambiance and the staff was friendly",
        "The waiter was rude and service was slow",
        "Best restaurant ever highly recommended",
        "Average food but good atmosphere",
        "Terrible taste and expensive menu",
        "Delicious desserts and quick service",
        "Not worth the money",
        "Fantastic experience and tasty food"
    ]
}

df = pd.DataFrame(sample_reviews)

def analyze_sentiment(review):
    polarity = TextBlob(review).sentiment.polarity
    if polarity > 0.1: return "Positive"
    elif polarity < -0.1: return "Negative"
    else: return "Neutral"

df["Sentiment"] = df["Review"].apply(analyze_sentiment)

# ==========================================
# GUI SETUP
# ==========================================

root = tk.Tk()
root.title("AI Restaurant Review Analyzer Pro")
root.geometry("1400x850")
root.configure(bg="#0a0a0a")

# Global variables for charts
canvas_pie = None
canvas_word = None

# ==========================================
# FUNCTIONS
# ==========================================

def update_visuals():
    global canvas_pie, canvas_word, df
    
    # 1. Update Pie Chart
    for child in right_frame.winfo_children():
        if isinstance(child, tk.Canvas): child.destroy()
        
    sentiment_counts = df["Sentiment"].value_counts()
    fig1, ax1 = plt.subplots(figsize=(4, 3.5), dpi=100)
    fig1.patch.set_facecolor("#0a0a0a")
    
    colors = {"Positive": "lime", "Negative": "red", "Neutral": "yellow"}
    current_colors = [colors[s] for s in sentiment_counts.index]
    
    ax1.pie(sentiment_counts, labels=sentiment_counts.index, autopct="%1.1f%%", 
            startangle=90, colors=current_colors, textprops={"color": "white"})
    
    canvas_pie = FigureCanvasTkAgg(fig1, master=right_frame)
    canvas_pie.draw()
    canvas_pie.get_tk_widget().pack(pady=5)

    # 2. Update Word Cloud
    text = " ".join(df["Review"])
    wc = WordCloud(width=600, height=300, background_color="black", colormap="Set2").generate(text)
    
    fig2, ax2 = plt.subplots(figsize=(5, 2.5), dpi=100)
    fig2.patch.set_facecolor("#0a0a0a")
    ax2.imshow(wc, interpolation="bilinear")
    ax2.axis("off")
    
    canvas_word = FigureCanvasTkAgg(fig2, master=right_frame)
    canvas_word.draw()
    canvas_word.get_tk_widget().pack(pady=5)

def add_review():
    global df
    review_text = review_entry.get()
    if not review_text.strip():
        messagebox.showwarning("Input Error", "Please enter a review")
        return

    sentiment = analyze_sentiment(review_text)
    
    # Update DataFrame and Table
    new_row = pd.DataFrame({"Review": [review_text], "Sentiment": [sentiment]})
    df = pd.concat([df, new_row], ignore_index=True)
    tree.insert("", 0, values=(review_text, sentiment)) # Insert at top
    
    # Update Status Label
    color = "lime" if sentiment == "Positive" else "red" if sentiment == "Negative" else "yellow"
    status_label.config(text=f"Last Entry: {sentiment}", fg=color)
    
    review_entry.delete(0, tk.END)
    update_visuals()

# ==========================================
# LAYOUT STRUCTURE
# ==========================================

header = tk.Label(root, text="AI RESTAURANT REVIEW ANALYZER", font=("Arial", 28, "bold"), fg="white", bg="#0a0a0a")
header.pack(pady=20)

main_container = tk.Frame(root, bg="#0a0a0a")
main_container.pack(fill=tk.BOTH, expand=True, padx=20)

# Left: Data Entry & Table
left_panel = tk.Frame(main_container, bg="#0a0a0a")
left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

# Input Section
input_group = tk.LabelFrame(left_panel, text=" New Review ", fg="yellow", bg="#0a0a0a", font=("Arial", 12))
input_group.pack(fill=tk.X, pady=10, padx=5)

review_entry = tk.Entry(input_group, font=("Arial", 14), bg="#1a1a1a", fg="white", insertbackground="white", borderwidth=0)
review_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10, pady=15, ipady=8)

btn = tk.Button(input_group, text="ANALYZE", command=add_review, bg="lime", fg="black", font=("Arial", 12, "bold"), padx=20)
btn.pack(side=tk.RIGHT, padx=10)

status_label = tk.Label(left_panel, text="Ready to analyze...", font=("Arial", 12), bg="#0a0a0a", fg="#888")
status_label.pack(anchor="w", padx=10)

# Table
style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview", background="#1a1a1a", foreground="white", fieldbackground="#1a1a1a", rowheight=35)
style.configure("Treeview.Heading", background="#333", foreground="cyan", font=("Arial", 11, "bold"))

tree = ttk.Treeview(left_panel, columns=("Review", "Sentiment"), show="headings")
tree.heading("Review", text="REVIEW CONTENT")
tree.heading("Sentiment", text="SENTIMENT")
tree.column("Review", width=500)
tree.column("Sentiment", width=120, anchor="center")
tree.pack(fill=tk.BOTH, expand=True, pady=10)

for _, row in df.iloc[::-1].iterrows(): # Show newest at top
    tree.insert("", tk.END, values=(row["Review"], row["Sentiment"]))

# Right: Analytics
right_frame = tk.Frame(main_container, bg="#0a0a0a", width=500)
right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(20, 0))

tk.Label(right_frame, text="SENTIMENT SPLIT", font=("Arial", 14, "bold"), bg="#0a0a0a", fg="yellow").pack()
# (Charts will be injected here by update_visuals)

# Initialize
update_visuals()
root.bind("<Return>", lambda e: add_review())
root.mainloop()