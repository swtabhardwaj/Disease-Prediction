import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk
import os



# ---------- Model Trainer ----------
def train_model():
    global model, le, all_symptoms, diseases, df
    try:
        df = pd.read_csv("Training.csv")
    except Exception as e:
        messagebox.showerror("Dataset Error", f"Training.csv could not be loaded:\n{e}")
        exit()
    X = df.drop(columns=['prognosis'])
    y = df['prognosis']
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X, y_encoded)
    all_symptoms = sorted(list(X.columns))
    diseases = sorted(list(le.classes_))

train_model()

# ---------- Home Page ----------
def show_home_page():
    home = tk.Tk()
    home.title("Welcome")
    home.state("zoomed")

    try:
        bg_img = Image.open("rix1.jpg")
        home.update_idletasks()
        screen_width = home.winfo_screenwidth()
        screen_height = home.winfo_screenheight()
        bg_img = bg_img.resize((screen_width, screen_height))
        bg_photo = ImageTk.PhotoImage(bg_img)
        bg_label = tk.Label(home, image=bg_photo)
        bg_label.image = bg_photo
        bg_label.place(x=0, y=0, relwidth=1, relheight=1)
    except Exception as e:
        messagebox.showerror("Image Error", f"rix1.jpg could not be loaded:\n{e}")
        home.destroy()
        return

    # -------- Info Frame (Left Top) --------
    info_frame = tk.Frame(home, bg="white", width=screen_width // 2)
    info_frame.pack(side="left", anchor="n", padx=20, pady=60)

    tk.Label(info_frame, text="SYMPTOM SENSE", font=("Helvetica", 32, "bold"),
             fg="#1565c0", bg="white").pack(pady=(0, 20), padx=180, anchor="w")

    info = (
        "------------------------ABOUT MODEL---------------------\n"
        "\n"
        "*This system uses machine learning to predict possible diseases based on symptoms you provide.\n"
        "\n"
        "*It uses a Random Forest classifier trained on a comprehensive dataset of common illnesses.\n"
        "\n"
        "*You can also view symptoms of diseases, add new symptoms or diseases, and track your prediction history."
        "\n"
        "*This system have dataset about disease and their symptoms which helps you to detect disease accracy\n"
        "\n"
        "*Aim behind building this system to help a user to get personalized disease prediction and accurate insights\n"
        "\n"
        "*Empowers health healthcare professionals with data-driven insights"
        "\n"
       # "*We welcome you to unlock the power of data to predict and prevent disease"
       # "\n"
        

    )
    
    tk.Label(info_frame, text=info, font=("Arial", 20), bg="white", justify="left", wraplength=screen_width//2 - 60).pack(padx=30, anchor="w")

    # -------- Buttons on Bottom Right --------
    button_frame = tk.Frame(home, bg="white")
    button_frame.place(relx=1.0, rely=1.0, anchor="se", x=-30, y=-30)

    tk.Button(button_frame, text="Login", font=("Arial", 16, "bold"), bg="#4caf50", fg="white",
              command=lambda: [home.destroy(), show_login_window()]).pack(pady=10, anchor="e", fill="x")

    tk.Button(button_frame, text="Exit", font=("Arial", 12), bg="#f44336", fg="white",
              command=home.destroy).pack(anchor="e", fill="x")

    home.mainloop()



# ---------- Login Window ----------
def show_login_window():
    login = tk.Tk()
    login.title("User Login")
    login.state("zoomed")

    try:
        bg_img = Image.open("rix.jpg")
        screen_width = login.winfo_screenwidth()
        screen_height = login.winfo_screenheight()
        bg_img = bg_img.resize((screen_width, screen_height))
        bg_photo = ImageTk.PhotoImage(bg_img)
        bg_label = tk.Label(login, image=bg_photo)
        bg_label.image = bg_photo
        bg_label.place(x=0, y=0, relwidth=1, relheight=1)
    except Exception as e:
        messagebox.showerror("Image Error", f"rix.jpg could not be loaded:\n{e}")
        login.destroy()
        return

    center_frame = tk.Frame(login, bg="#ffffff", bd=2)
    center_frame.pack(expand=True, padx=20, pady=40)

    tk.Label(center_frame, text="LOGIN TO SYMPTOM SENSE", font=("Helvetica", 22, "bold"),
             bg="#ffffff", fg="#1565c0").pack(pady=20)

    form_frame = tk.Frame(center_frame, bg="#ffffff")
    form_frame.pack()

    tk.Label(form_frame, text="NAME:", font=("Arial", 16), bg="#ffffff").grid(row=0, column=0, pady=10, sticky="e")
    username_entry = tk.Entry(form_frame, font=("Arial", 14), width=30)
    username_entry.grid(row=0, column=1, pady=10)

    tk.Label(form_frame, text="PASSWORD:", font=("Arial", 16), bg="#ffffff").grid(row=1, column=0, pady=10, sticky="e")
    password_entry = tk.Entry(form_frame, font=("Arial", 14), width=30, show="*")
    password_entry.grid(row=1, column=1, pady=10)

    tk.Label(form_frame, text="AGE:", font=("Arial", 16), bg="#ffffff").grid(row=2, column=0, pady=10, sticky="e")
    age_entry = tk.Entry(form_frame, font=("Arial", 14), width=30)
    age_entry.grid(row=2, column=1, pady=10)

    tk.Label(form_frame, text="GENDER:", font=("Arial", 16), bg="#ffffff").grid(row=3, column=0, pady=10, sticky="e")
    gender_combo = ttk.Combobox(form_frame, values=["Male", "Female", "Other"], font=("Arial", 14), width=28)
    gender_combo.grid(row=3, column=1, pady=10)

    def save_user_data():
        username = username_entry.get().strip()
        password = password_entry.get().strip()
        age = age_entry.get().strip()
        gender = gender_combo.get().strip()

        if not username or not password or not age or not gender:
            messagebox.showwarning("Missing Info", "Please fill all the fields.")
            return
        if not age.isdigit():
            messagebox.showwarning("Invalid Age", "Please enter a valid number for age.")
            return

        if messagebox.askyesno("Confirm", "Do you want to continue with these details?"):
            user_df = pd.DataFrame([[username, password, age, gender]], columns=["Username", "Password", "Age", "Gender"])
            if os.path.exists("user_data.csv"):
                user_df.to_csv("user_data.csv", mode='a', header=False, index=False)
            else:
                user_df.to_csv("user_data.csv", index=False)

            global user_info
            user_info = {"Username": username, "Age": age, "Gender": gender}

            login.destroy()
            show_main_window()

    tk.Button(center_frame, text="Submit", font=("Arial", 14, "bold"), bg="#4caf50", fg="white",
              command=save_user_data).pack(pady=20)

    tk.Button(center_frame, text="Back to Home", font=("Arial", 12), bg="#f44336", fg="white",
              command=lambda: [login.destroy(), show_home_page()]).pack(pady=5)

    login.mainloop()

# ---------- Main Window ----------
def show_main_window():
    global symptom_vars, typed_symptoms, result_label, disease_combo, symptom_info_label
    global new_disease_entry, new_symptom_entry, inner_frame

    root = tk.Tk()
    root.title("Disease Prediction System")
    root.state("zoomed")

    try:
        bg_image = Image.open("big.jpg")
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        bg_image = bg_image.resize((screen_width, screen_height))
        bg_photo = ImageTk.PhotoImage(bg_image)
        background_label = tk.Label(root, image=bg_photo)
        background_label.image = bg_photo
        background_label.place(x=0, y=0, relwidth=1, relheight=1)
    except:
        messagebox.showerror("Missing Image", "Background image 'big.jpg' not found.")
        root.destroy()
        return

    main_frame = tk.Frame(root, bg="#e0f7fa")
    main_frame.pack(fill="both", expand=True)

    left_frame = tk.Frame(main_frame, bg="#e0f7fa", width=screen_width // 2)
    left_frame.pack(side="left", fill="both", expand=True)

    right_frame = tk.Frame(main_frame, bg="#f3f3f3", width=screen_width // 2)
    right_frame.pack(side="right", fill="both", expand=True)

    bottom_btn_frame = tk.Frame(root, bg="#cfd8dc")
    bottom_btn_frame.pack(side="bottom", fill="x")

    tk.Button(bottom_btn_frame, text="View History", font=("Arial", 12), bg="#64b5f6", fg="white",
              command=show_history).pack(side="right", padx=10, pady=10)
    tk.Button(bottom_btn_frame, text="Logout", font=("Arial", 12), bg="#ff8a65", fg="white",
              command=lambda: [root.destroy(), show_home_page()]).pack(side="right", padx=10, pady=10)

    
    tk.Label(left_frame, text="Disease Prediction", font=("Helvetica", 26, "bold"),
             bg="#e0f7fa", fg="#00796b").pack(pady=20)

    tk.Label(left_frame, text="Enter symptoms (comma-separated):", font=("Arial", 14), bg="#e0f7fa").pack()
    typed_symptoms = tk.Entry(left_frame, font=("Arial", 13), width=60)
    typed_symptoms.pack(pady=10)
    tk.Label(left_frame, text="(e.g. cough, headache)", font=("Arial", 10, "italic"), bg="#e0f7fa", fg="gray").pack()

    def apply_typed_symptoms():
        typed = typed_symptoms.get().lower().replace("-", " ").replace("_", " ")
        selected = [s.strip() for s in typed.split(",") if s.strip()]
        for sym in all_symptoms:
            readable = sym.lower().replace("_", " ")
            if readable in selected:
                symptom_vars[sym].set(1)

    tk.Button(left_frame, text="\u2713 Apply Symptoms", command=apply_typed_symptoms,
              font=("Arial", 14, "bold"), bg="#4db6ac", fg="white").pack(pady=5)

    scroll_frame = tk.Frame(left_frame, bg="#e0f7fa")
    scroll_frame.pack(pady=10, fill="both", expand=True)

    canvas = tk.Canvas(scroll_frame, bg="#f1f8e9")
    scrollbar = ttk.Scrollbar(scroll_frame, orient="vertical", command=canvas.yview)
    inner_frame = tk.Frame(canvas, bg="#f1f8e9")
    canvas.create_window((0, 0), window=inner_frame, anchor="nw")
    inner_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(-1 * (e.delta // 120), "units")))
    canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))
        # --- Keyboard scrolling support ---
    def scroll_with_keys(event):
        if event.keysym == "Up":
            canvas.yview_scroll(-1, "units")
        elif event.keysym == "Down":
            canvas.yview_scroll(1, "units")
        elif event.keysym == "Prior":  # Page Up
            canvas.yview_scroll(-1, "pages")
        elif event.keysym == "Next":   # Page Down
            canvas.yview_scroll(1, "pages")
        elif event.keysym == "Home":
            canvas.yview_moveto(0)
        elif event.keysym == "End":
            canvas.yview_moveto(1)

    # Bind keys globally (works anywhere in the main window)
    root.bind_all("<Up>", scroll_with_keys)
    root.bind_all("<Down>", scroll_with_keys)
    root.bind_all("<Prior>", scroll_with_keys)  # Page Up
    root.bind_all("<Next>", scroll_with_keys)   # Page Down
    root.bind_all("<Home>", scroll_with_keys)
    root.bind_all("<End>", scroll_with_keys)


    symptom_vars = {}
    for symptom in all_symptoms:
        var = tk.IntVar()
        cb = tk.Checkbutton(inner_frame, text=symptom.replace("_", " ").title(),
                            variable=var, bg="#f1f8e9", font=("Arial", 12), anchor="w")
        cb.pack(fill="x", padx=10)
        symptom_vars[symptom] = var

    def predict_disease():
        apply_typed_symptoms()
        input_vector = [symptom_vars[sym].get() for sym in all_symptoms]
        if not any(input_vector):
            messagebox.showwarning("Input Error", "Please select or type at least one symptom.")
            return
        pred_encoded = model.predict([input_vector])[0]
        pred_disease = le.inverse_transform([pred_encoded])[0]
        prob = model.predict_proba([input_vector])[0]
        confidence = max(prob) * 100
        result_label.config(text=f"Prediction: {pred_disease}\nConfidence: {confidence:.2f}%", fg="#004d40")

        try:
            row = {
                "Username": user_info.get("Username", ""),
                "Age": user_info.get("Age", ""),
                "Gender": user_info.get("Gender", ""),
                "Symptoms": ", ".join([s.replace("_", " ") for s, v in symptom_vars.items() if v.get()]),
                "Predicted Disease": pred_disease,
                "Confidence": f"{confidence:.2f}%"
            }
            df_history = pd.DataFrame([row])
            if os.path.exists("predict.csv"):
                df_history.to_csv("predict.csv", mode='a', index=False, header=False)
            else:
                df_history.to_csv("predict.csv", index=False)
        except Exception as e:
            messagebox.showwarning("Warning", f"Could not save prediction:\n{e}")

    def reset_selection():
        for var in symptom_vars.values():
            var.set(0)
        typed_symptoms.delete(0, tk.END)
        result_label.config(text="")

    tk.Button(left_frame, text="Predict Disease", command=predict_disease,
              font=("Arial", 14, "bold"), bg="#00796b", fg="white").pack(pady=10)
    tk.Button(left_frame, text="Reset", command=reset_selection,
              font=("Arial", 12), bg="#e57373", fg="white").pack(pady=5)

    result_label = tk.Label(left_frame, text="", font=("Arial", 18), bg="#e0f7fa", fg="#004d40")
    result_label.pack(pady=10)

    tk.Label(right_frame, text="Symptoms of a Disease", font=("Helvetica", 24, "bold"),
             bg="#f3f3f3", fg="#2e7d32").pack(pady=20)

    tk.Label(right_frame, text="Select a disease:", font=("Arial", 14), bg="#f3f3f3").pack()
    disease_combo = ttk.Combobox(right_frame, values=diseases, font=("Arial", 13), width=50)
    disease_combo.pack(pady=5)

    def show_symptoms_for_selected_disease():
        selected_disease = disease_combo.get()
        if not selected_disease:
            messagebox.showwarning("Select Disease", "Please select a disease.")
            return
        disease_samples = df[df['prognosis'] == selected_disease].drop(columns=['prognosis'])
        symptom_means = disease_samples.mean().round()
        matched = [sym.replace("_", " ").title() for sym, val in symptom_means.items() if int(val) == 1]
        if matched:
            symptom_info_label.config(text="Common Symptoms:\n" + "\n".join(matched),
                                      fg="#2e7d32", font=("Arial", 13), justify="left")
        else:
            symptom_info_label.config(text="No common symptoms found.", fg="red")

    tk.Button(right_frame, text="Show Symptoms", command=show_symptoms_for_selected_disease,
              font=("Arial", 14, "bold"), bg="#00796b", fg="white").pack(pady=20)

    symptom_info_label = tk.Label(right_frame, text="", font=("Arial", 13), bg="#f3f3f3", justify="left")
    symptom_info_label.pack(pady=10)

    tk.Label(right_frame, text="Add New Symptom", font=("Helvetica", 18, "bold"),
             bg="#f3f3f3", fg="#1565c0").pack(pady=20)
    tk.Label(right_frame, text="Symptom Name:", font=("Arial", 13), bg="#f3f3f3").pack()
    new_symptom_entry = tk.Entry(right_frame, font=("Arial", 13), width=50)
    new_symptom_entry.pack(pady=5)

    def add_new_symptom():
        new_symptom = new_symptom_entry.get().strip().lower().replace(" ", "_")
        if not new_symptom:
            messagebox.showerror("Input Error", "Please enter a symptom name.")
            return
        if new_symptom in all_symptoms:
            messagebox.showwarning("Duplicate", "This symptom already exists.")
            return
        if messagebox.askyesno("Confirm", f"Add symptom '{new_symptom.replace('_', ' ')}'?"):
            all_symptoms.append(new_symptom)
            df[new_symptom] = 0
            df.to_csv("Training.csv", index=False)
            train_model()
            var = tk.IntVar()
            cb = tk.Checkbutton(inner_frame, text=new_symptom.replace("_", " ").title(),
                                variable=var, bg="#f1f8e9", font=("Arial", 12), anchor="w")
            cb.pack(fill="x", padx=10)
            symptom_vars[new_symptom] = var
            messagebox.showinfo("Success", f"Symptom '{new_symptom.replace('_', ' ').title()}' added!")
            new_symptom_entry.delete(0, tk.END)

    tk.Button(right_frame, text="\u2795 Add Symptom", command=add_new_symptom,
              font=("Arial", 13), bg="#42a5f5", fg="white").pack(pady=10)

    # --- Add New Disease Section ---
    tk.Label(right_frame, text="Add New Disease", font=("Helvetica", 18, "bold"),
             bg="#f3f3f3", fg="#1565c0").pack(pady=20)
    tk.Label(right_frame, text="Disease Name:", font=("Arial", 13), bg="#f3f3f3").pack()
    new_disease_entry = tk.Entry(right_frame, font=("Arial", 13), width=50)
    new_disease_entry.pack(pady=5)

    def add_new_disease():
        new_disease = new_disease_entry.get().strip().lower()
        if not new_disease:
            messagebox.showerror("Input Error", "Please enter a disease name.")
            return
        if new_disease in diseases:
            messagebox.showwarning("Duplicate", "This disease already exists.")
            return

        if messagebox.askyesno("Confirm", f"Add disease '{new_disease.title()}'?"):
            new_row = {symptom: 0 for symptom in all_symptoms}
            new_row['prognosis'] = new_disease
            df.loc[len(df)] = new_row
            df.to_csv("Training.csv", index=False)
            train_model()

            disease_combo['values'] = diseases  # Refresh combobox
            messagebox.showinfo("Success", f"Disease '{new_disease.title()}' added!")
            new_disease_entry.delete(0, tk.END)
    tk.Button(right_frame, text="\u2795 Add Disease", command=add_new_disease,
              font=("Arial", 13), bg="#66bb6a", fg="white").pack(pady=10)


# ---------- Show History ----------
def show_history():
    history_win = tk.Toplevel()
    history_win.title("Prediction History")
    history_win.geometry("900x500")
    history_win.configure(bg="#ffffff")

    try:
        df = pd.read_csv("predict.csv")
        text = tk.Text(history_win, font=("Arial", 12))
        text.pack(fill="both", expand=True)
        text.insert("1.0", df.to_string(index=False))
    except:
        messagebox.showerror("File Error", "No prediction history found.")

# ---------- Start App ----------
show_home_page()
