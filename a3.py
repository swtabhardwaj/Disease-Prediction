# symptom_sense_app.py
import os
import sys
import hashlib
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk

# -------------------------
# Utility functions
# -------------------------
def file_sha256(path):
    """Return SHA256 hex digest of a file. If file missing, return None."""
    try:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                h.update(chunk)
        return h.hexdigest()
    except Exception:
        return None

def hash_password(password: str) -> str:
    """Return sha256 hex digest of a password string."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def maximize_window(win):
    """Cross-platform maximize fullscreen helper."""
    try:
        if os.name == "nt":
            win.state("zoomed")
        else:
            # Works for many Linux window managers / mac when available
            win.attributes("-zoomed", True)
    except Exception:
        try:
            win.attributes("-fullscreen", True)
        except Exception:
            pass

# -------------------------
# Application Class
# -------------------------
class SymptomSenseApp:
    def __init__(self, master=None):
        # file paths
        self.training_csv = "Training.csv"
        self.model_file = "model.pkl"
        self.model_hash_file = "training_hash.txt"
        self.user_file = "user_data.csv"
        self.predict_file = "predict.csv"

        # runtime state
        self.df = None               # pandas DataFrame for training data
        self.model = None            # trained sklearn model
        self.le = None               # LabelEncoder
        self.all_symptoms = []       # list of symptom column names
        self.diseases = []           # list of disease names
        self.user_info = None        # {"Username":..,"Age":..,"Gender":..}

        # Main Tk root (keep reference)
        self.root = master if master is not None else tk.Tk()
        self.root.withdraw()  # we'll show windows as needed

        # Try to load dataset and model
        if not os.path.exists(self.training_csv):
            messagebox.showerror("Missing dataset", f"Training dataset '{self.training_csv}' not found. Please add it and restart.")
            sys.exit(1)

        # Load dataset and model (if cached)
        self._load_dataset()
        self._load_or_train_model(startup=True)

        # Launch home page
        self.show_home_page()

    # -------------------------
    # Dataset & model handling
    # -------------------------
    def _load_dataset(self):
        """Load Training.csv into self.df and populate symptom/disease lists."""
        try:
            self.df = pd.read_csv(self.training_csv)
        except Exception as e:
            messagebox.showerror("Dataset Error", f"Could not load '{self.training_csv}':\n{e}")
            sys.exit(1)

        # Ensure 'prognosis' column exists
        if 'prognosis' not in self.df.columns:
            messagebox.showerror("Dataset Error", "Training CSV must include a 'prognosis' column (disease labels).")
            sys.exit(1)

        # Features are all columns except 'prognosis'
        self.all_symptoms = sorted([c for c in self.df.columns if c != 'prognosis'])
        # Build diseases list (unique prognosis)
        self.diseases = sorted(self.df['prognosis'].astype(str).unique().tolist())

    def _load_or_train_model(self, startup=False):
        """
        Load model.pkl if present and dataset hash unchanged, otherwise train.
        If 'startup' True, suppress some noisy messages (we're still GUI-driven).
        """
        current_hash = file_sha256(self.training_csv)
        saved_hash = None
        if os.path.exists(self.model_hash_file):
            try:
                with open(self.model_hash_file, "r") as fh:
                    saved_hash = fh.read().strip()
            except Exception:
                saved_hash = None

        if os.path.exists(self.model_file) and saved_hash and saved_hash == current_hash:
            # Load model from disk
            try:
                data = joblib.load(self.model_file)
                self.model = data.get("model")
                self.le = data.get("le")
                # make sure label encoder/diseases consistent
                if self.le is None or self.model is None:
                    raise ValueError("Saved model file missing expected data.")
                # refresh diseases & symptoms (in case)
                self.diseases = sorted(list(self.le.classes_))
                if not startup:
                    messagebox.showinfo("Model Loaded", "Saved model loaded (no dataset changes detected).")
                return
            except Exception as e:
                # Fall through to retrain
                if not startup:
                    messagebox.showwarning("Model Load Failed", f"Failed to load saved model: {e}\nRetraining model.")
        # Else retrain
        self._train_model()
        # Save model and dataset hash
        try:
            joblib.dump({"model": self.model, "le": self.le}, self.model_file)
            if current_hash:
                with open(self.model_hash_file, "w") as fh:
                    fh.write(current_hash)
        except Exception as e:
            if not startup:
                messagebox.showwarning("Model Save Warning", f"Trained model could not be saved: {e}")

    def _train_model(self):
        """Train RandomForest on the current self.df."""
        # Features and label
        X = self.df.drop(columns=['prognosis'])
        y = self.df['prognosis'].astype(str)

        # Fit label encoder and model
        self.le = LabelEncoder()
        y_encoded = self.le.fit_transform(y)
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        try:
            self.model.fit(X, y_encoded)
        except Exception as e:
            messagebox.showerror("Training Error", f"Model training failed: {e}")
            sys.exit(1)

        # Refresh symptom/disease lists
        self.all_symptoms = sorted(list(X.columns))
        self.diseases = sorted(list(self.le.classes_))

    def _retrain_and_save(self):
        """Call when dataset changed: retrain and persist model + hash."""
        self._train_model()
        try:
            joblib.dump({"model": self.model, "le": self.le}, self.model_file)
            current_hash = file_sha256(self.training_csv)
            if current_hash:
                with open(self.model_hash_file, "w") as fh:
                    fh.write(current_hash)
        except Exception as e:
            messagebox.showwarning("Model Save Warning", f"Could not save model: {e}")

    # -------------------------
    # UI: Home Page
    # -------------------------
    def show_home_page(self):
        self.home = tk.Toplevel(self.root)
        self.home.title("Welcome to Symptom Sense")
        maximize_window(self.home)
        # Background image (optional)
        try:
            img = Image.open("rix1.jpg")
            screen_w = self.home.winfo_screenwidth()
            screen_h = self.home.winfo_screenheight()
            img = img.resize((screen_w, screen_h))
            photo = ImageTk.PhotoImage(img)
            bg = tk.Label(self.home, image=photo)
            bg.image = photo
            bg.place(x=0, y=0, relwidth=1, relheight=1)
        except Exception:
            # ignore missing image, continue with a simple layout
            pass

        # Info frame
        info_frame = tk.Frame(self.home, bg="white")
        info_frame.pack(side="left", fill="both", expand=True, padx=40, pady=40)

        tk.Label(info_frame, text="SYMPTOM SENSE", font=("Helvetica", 32, "bold"), fg="#1565c0", bg="white").pack(anchor="nw", pady=(10,20))
        about_text = (
            "This system predicts possible diseases from symptoms using a Random Forest model.\n\n"
            "Features:\n"
            "- Enter/check symptoms, predict disease + confidence.\n"
            "- Add new diseases/symptoms and edit their mappings.\n"
            "- Secure registration/login (passwords are hashed).\n"
            "- Prediction history saved (viewable in-app).\n"
        )
        tk.Label(info_frame, text=about_text, font=("Arial", 14), bg="white", justify="left").pack(anchor="nw")

        # Buttons frame
        btn_frame = tk.Frame(self.home, bg="white")
        btn_frame.pack(side="right", anchor="se", padx=40, pady=40)

        tk.Button(btn_frame, text="Login / Register", font=("Arial", 16, "bold"), bg="#4caf50", fg="white",
                  command=lambda: [self.home.destroy(), self.show_auth_window()]).pack(fill="x", pady=8)
        tk.Button(btn_frame, text="Exit", font=("Arial", 12), bg="#f44336", fg="white",
                  command=lambda: self._exit_app()).pack(fill="x")
        self.home.protocol("WM_DELETE_WINDOW", self._exit_app)

        self.root.deiconify()
        self.home.focus_force()

    def _exit_app(self):
        # close root and quit
        try:
            self.root.quit()
            self.root.destroy()
            os._exit(0)
        except Exception:
            sys.exit(0)

    # -------------------------
    # UI: Authentication (Login/Register)
    # -------------------------
    def show_auth_window(self):
        """Window where user can choose to login or register."""
        self.auth_win = tk.Toplevel(self.root)
        self.auth_win.title("User Authentication")
        maximize_window(self.auth_win)

        # Frame for form
        frame = tk.Frame(self.auth_win, bg="#ffffff", padx=20, pady=20)
        frame.pack(expand=True)

        tk.Label(frame, text="USERNAME:", font=("Arial", 14), bg="#ffffff").grid(row=0, column=0, sticky="e", pady=6)
        self.auth_username = tk.Entry(frame, font=("Arial", 14), width=30)
        self.auth_username.grid(row=0, column=1, pady=6)

        tk.Label(frame, text="PASSWORD:", font=("Arial", 14), bg="#ffffff").grid(row=1, column=0, sticky="e", pady=6)
        self.auth_password = tk.Entry(frame, font=("Arial", 14), width=30, show="*")
        self.auth_password.grid(row=1, column=1, pady=6)

        tk.Label(frame, text="AGE:", font=("Arial", 14), bg="#ffffff").grid(row=2, column=0, sticky="e", pady=6)
        self.auth_age = tk.Entry(frame, font=("Arial", 14), width=30)
        self.auth_age.grid(row=2, column=1, pady=6)

        tk.Label(frame, text="GENDER:", font=("Arial", 14), bg="#ffffff").grid(row=3, column=0, sticky="e", pady=6)
        self.auth_gender = ttk.Combobox(frame, values=["Male", "Female", "Other"], font=("Arial", 14), width=28)
        self.auth_gender.grid(row=3, column=1, pady=6)

        # Buttons: Login and Register
        btn_frame = tk.Frame(frame, bg="#ffffff")
        btn_frame.grid(row=4, column=0, columnspan=2, pady=16)

        tk.Button(btn_frame, text="Login", font=("Arial", 12, "bold"), bg="#1976d2", fg="white",
                  command=self._attempt_login).pack(side="left", padx=8)
        tk.Button(btn_frame, text="Register", font=("Arial", 12, "bold"), bg="#4caf50", fg="white",
                  command=self._attempt_register).pack(side="left", padx=8)
        tk.Button(btn_frame, text="Back", font=("Arial", 12), bg="#f44336", fg="white",
                  command=lambda: [self.auth_win.destroy(), self.show_home_page()]).pack(side="left", padx=8)

        self.auth_win.focus_force()

    def _attempt_register(self):
        username = self.auth_username.get().strip()
        password = self.auth_password.get().strip()
        age = self.auth_age.get().strip()
        gender = self.auth_gender.get().strip()

        if not username or not password or not age or not gender:
            messagebox.showwarning("Missing Info", "Please fill all fields to register.")
            return
        if not age.isdigit():
            messagebox.showwarning("Invalid Age", "Please enter a valid numeric age.")
            return

        # Check if user exists
        if os.path.exists(self.user_file):
            try:
                users_df = pd.read_csv(self.user_file)
                if username in users_df['Username'].astype(str).values:
                    messagebox.showwarning("User Exists", "A user with this username already exists. Please login or pick another username.")
                    return
            except Exception:
                # proceed to create file
                pass

        if not messagebox.askyesno("Confirm", f"Register as '{username}'?"):
            return

        # Hash password then save
        pw_hash = hash_password(password)
        new_row = pd.DataFrame([[username, pw_hash, age, gender]], columns=["Username", "PasswordHash", "Age", "Gender"])
        try:
            if os.path.exists(self.user_file):
                new_row.to_csv(self.user_file, mode='a', header=False, index=False)
            else:
                new_row.to_csv(self.user_file, index=False)
        except Exception as e:
            messagebox.showerror("Save Error", f"Could not save user: {e}")
            return

        self.user_info = {"Username": username, "Age": age, "Gender": gender}
        messagebox.showinfo("Registered", f"Registered successfully as {username}.")
        self.auth_win.destroy()
        self.show_main_window()

    def _attempt_login(self):
        username = self.auth_username.get().strip()
        password = self.auth_password.get().strip()

        if not username or not password:
            messagebox.showwarning("Missing Info", "Please enter username and password.")
            return

        if not os.path.exists(self.user_file):
            messagebox.showerror("No Users", "No users registered yet. Please register first.")
            return

        try:
            users_df = pd.read_csv(self.user_file, dtype=str)
            # normalize columns in case of old files
            if 'PasswordHash' not in users_df.columns:
                # old format (Password column): accept but warn
                if 'Password' in users_df.columns:
                    users_df['PasswordHash'] = users_df['Password'].apply(lambda p: hash_password(str(p)))
                else:
                    users_df['PasswordHash'] = ''
            match = users_df[users_df['Username'] == username]
            if match.empty:
                messagebox.showerror("Login Failed", "Username not found. Please register.")
                return
            stored_hash = str(match.iloc[0]['PasswordHash'])
            if hash_password(password) != stored_hash:
                messagebox.showerror("Login Failed", "Incorrect password.")
                return
            # success
            age = str(match.iloc[0].get('Age', ''))
            gender = str(match.iloc[0].get('Gender', ''))
            self.user_info = {"Username": username, "Age": age, "Gender": gender}
            messagebox.showinfo("Login Successful", f"Welcome back, {username}!")
            self.auth_win.destroy()
            self.show_main_window()
        except Exception as e:
            messagebox.showerror("Login Error", f"Could not complete login: {e}")

    # -------------------------
    # UI: Main Window (app core)
    # -------------------------
    def show_main_window(self):
        """Main application window where predictions happen."""
        self.main_win = tk.Toplevel(self.root)
        self.main_win.title("Disease Prediction System")
        maximize_window(self.main_win)
        self.main_win.protocol("WM_DELETE_WINDOW", lambda: [self.main_win.destroy(), self.show_home_page()])

        # Background (optional)
        try:
            img = Image.open("big.jpg")
            sw = self.main_win.winfo_screenwidth()
            sh = self.main_win.winfo_screenheight()
            img = img.resize((sw, sh))
            photo = ImageTk.PhotoImage(img)
            bg = tk.Label(self.main_win, image=photo)
            bg.image = photo
            bg.place(x=0, y=0, relwidth=1, relheight=1)
        except Exception:
            pass

        # Main frames
        main_frame = tk.Frame(self.main_win, bg="#e0f7fa")
        main_frame.pack(fill="both", expand=True)

        left_frame = tk.Frame(main_frame, bg="#e0f7fa", width=600)
        left_frame.pack(side="left", fill="both", expand=True, padx=20, pady=20)

        right_frame = tk.Frame(main_frame, bg="#f3f3f3", width=500)
        right_frame.pack(side="right", fill="both", expand=True, padx=20, pady=20)

        # Bottom buttons
        bottom_frame = tk.Frame(self.main_win, bg="#cfd8dc")
        bottom_frame.pack(side="bottom", fill="x")
        tk.Button(bottom_frame, text="View History", font=("Arial", 12), bg="#64b5f6", fg="white",
                  command=self.show_history).pack(side="right", padx=8, pady=8)
        tk.Button(bottom_frame, text="Logout", font=("Arial", 12), bg="#ff8a65", fg="white",
                  command=lambda: [self.main_win.destroy(), self.show_home_page()]).pack(side="right", padx=8, pady=8)

        # Left: prediction UI
        tk.Label(left_frame, text="Disease Prediction", font=("Helvetica", 24, "bold"), bg="#e0f7fa", fg="#00796b").pack(pady=12)
        tk.Label(left_frame, text="Enter symptoms (comma-separated):", font=("Arial", 12), bg="#e0f7fa").pack()
        self.typed_entry = tk.Entry(left_frame, font=("Arial", 12), width=60)
        self.typed_entry.pack(pady=6)
        tk.Label(left_frame, text="(e.g. cough, headache)", font=("Arial", 10, "italic"), bg="#e0f7fa", fg="gray").pack()

        tk.Button(left_frame, text="Apply Typed Symptoms", command=self.apply_typed_symptoms, font=("Arial", 12), bg="#4db6ac", fg="white").pack(pady=4)

        # Scrollable checkboxes for symptoms
        symptom_area = tk.Frame(left_frame, bg="#e0f7fa")
        symptom_area.pack(fill="both", expand=True, pady=10)

        canvas = tk.Canvas(symptom_area, bg="#f1f8e9", height=350)
        scrollbar = ttk.Scrollbar(symptom_area, orient="vertical", command=canvas.yview)
        self.symptom_inner = tk.Frame(canvas, bg="#f1f8e9")
        canvas.create_window((0, 0), window=self.symptom_inner, anchor="nw")
        self.symptom_inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", lambda ev: canvas.yview_scroll(-1*(ev.delta//120), "units")))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))

        # IntVar container for checkboxes
        self.symptom_vars = {}
        self._build_symptom_checkboxes()

        # Predict & Reset buttons
        tk.Button(left_frame, text="Predict Disease", command=self.predict_disease, font=("Arial", 14, "bold"), bg="#00796b", fg="white").pack(pady=8)
        tk.Button(left_frame, text="Reset", command=self.reset_selection, font=("Arial", 12), bg="#e57373", fg="white").pack()

        # Prediction result
        self.result_label = tk.Label(left_frame, text="", font=("Arial", 16), bg="#e0f7fa", fg="#004d40")
        self.result_label.pack(pady=12)

        # Right: disease exploration + add symptom/disease
        tk.Label(right_frame, text="Symptoms of a Disease", font=("Helvetica", 20, "bold"), bg="#f3f3f3", fg="#2e7d32").pack(pady=10)
        tk.Label(right_frame, text="Select a disease:", font=("Arial", 12), bg="#f3f3f3").pack()
        self.disease_combo = ttk.Combobox(right_frame, values=self.diseases, font=("Arial", 12), width=40)
        self.disease_combo.pack(pady=6)

        tk.Button(right_frame, text="Show Symptoms", command=self.show_symptoms_for_selected, font=("Arial", 12), bg="#00796b", fg="white").pack(pady=6)
        self.symptom_info_label = tk.Label(right_frame, text="", font=("Arial", 12), bg="#f3f3f3", justify="left")
        self.symptom_info_label.pack(pady=6)

        # Add symptom
        tk.Label(right_frame, text="Add New Symptom", font=("Helvetica", 16, "bold"), bg="#f3f3f3", fg="#1565c0").pack(pady=(20,6))
        tk.Label(right_frame, text="Symptom Name:", bg="#f3f3f3").pack()
        self.new_symptom_entry = tk.Entry(right_frame, font=("Arial", 12), width=45)
        self.new_symptom_entry.pack(pady=4)
        tk.Button(right_frame, text="Add Symptom", command=self.add_new_symptom_popup, font=("Arial", 12), bg="#42a5f5", fg="white").pack(pady=6)

        # Add disease
        tk.Label(right_frame, text="Add New Disease", font=("Helvetica", 16, "bold"), bg="#f3f3f3", fg="#1565c0").pack(pady=(20,6))
        tk.Label(right_frame, text="Disease Name:", bg="#f3f3f3").pack()
        self.new_disease_entry = tk.Entry(right_frame, font=("Arial", 12), width=45)
        self.new_disease_entry.pack(pady=4)
        tk.Button(right_frame, text="Add Disease", command=self.add_new_disease_popup, font=("Arial", 12), bg="#66bb6a", fg="white").pack(pady=6)

        self.main_win.focus_force()

    def _build_symptom_checkboxes(self):
        """Create checkboxes inside self.symptom_inner for each symptom in self.all_symptoms."""
        # Clear existing
        for widget in self.symptom_inner.winfo_children():
            widget.destroy()
        self.symptom_vars = {}
        for sym in self.all_symptoms:
            var = tk.IntVar(value=0)
            cb = tk.Checkbutton(self.symptom_inner, text=sym.replace("_", " ").title(), variable=var, bg="#f1f8e9", anchor="w", font=("Arial", 11))
            cb.pack(fill="x", padx=8, pady=2)
            self.symptom_vars[sym] = var

    def apply_typed_symptoms(self):
        typed = self.typed_entry.get().strip()
        if not typed:
            return
        selected = [s.strip().lower().replace("-", " ").replace("_", " ") for s in typed.split(",") if s.strip()]
        # Simple exact match on readable symptom names
        for sym in self.all_symptoms:
            readable = sym.replace("_", " ").lower()
            if readable in selected:
                self.symptom_vars[sym].set(1)

    def reset_selection(self):
        for var in self.symptom_vars.values():
            var.set(0)
        self.typed_entry.delete(0, tk.END)
        self.result_label.config(text="")

    def predict_disease(self):
        # Ensure typed are applied
        self.apply_typed_symptoms()
        input_vector = [int(self.symptom_vars[s].get()) for s in self.all_symptoms]
        if not any(input_vector):
            messagebox.showwarning("Input Error", "Please select or type at least one symptom.")
            return
        try:
            pred_encoded = self.model.predict([input_vector])[0]
            pred_disease = self.le.inverse_transform([pred_encoded])[0]
            prob = self.model.predict_proba([input_vector])[0]
            confidence = max(prob) * 100
            self.result_label.config(text=f"Prediction: {pred_disease}\nConfidence: {confidence:.2f}%")
        except Exception as e:
            messagebox.showerror("Prediction Error", f"Could not predict: {e}")
            return

        # Save to history
        try:
            row = {
                "Username": self.user_info.get("Username", "") if self.user_info else "",
                "Age": self.user_info.get("Age", "") if self.user_info else "",
                "Gender": self.user_info.get("Gender", "") if self.user_info else "",
                "Symptoms": ", ".join([s.replace("_", " ") for s, v in self.symptom_vars.items() if v.get()]),
                "Predicted Disease": pred_disease,
                "Confidence": f"{confidence:.2f}%"
            }
            df_hist = pd.DataFrame([row])
            if os.path.exists(self.predict_file):
                df_hist.to_csv(self.predict_file, mode='a', header=False, index=False)
            else:
                df_hist.to_csv(self.predict_file, index=False)
        except Exception as e:
            messagebox.showwarning("Save Warning", f"Could not save prediction history: {e}")

    # -------------------------
    # Right panel helpers
    # -------------------------
    def show_symptoms_for_selected(self):
        sel = self.disease_combo.get().strip()
        if not sel:
            messagebox.showwarning("Select Disease", "Please select a disease from the dropdown.")
            return
        try:
            samples = self.df[self.df['prognosis'] == sel].drop(columns=['prognosis'])
            if samples.empty:
                self.symptom_info_label.config(text="No data rows for this disease.")
                return
            # symptom columns with mean rounded to 1 considered common
            symptom_means = samples.mean().round().astype(int)
            common = [sym.replace("_", " ").title() for sym, val in symptom_means.items() if int(val) == 1]
            if common:
                self.symptom_info_label.config(text="Common Symptoms:\n" + "\n".join(common), fg="#2e7d32")
            else:
                self.symptom_info_label.config(text="No common symptoms found.", fg="red")
        except Exception as e:
            messagebox.showerror("Error", f"Could not compute symptoms: {e}")

    # -------------------------
    # Add new disease flow
    # -------------------------
    def add_new_disease_popup(self):
        name = self.new_disease_entry.get().strip().lower()
        if not name:
            messagebox.showwarning("Input Error", "Please enter a disease name.")
            return
        if name in self.diseases:
            messagebox.showwarning("Duplicate", "This disease already exists.")
            return

        # Popup to select symptoms that belong to this new disease
        popup = tk.Toplevel(self.main_win)
        popup.title(f"Map symptoms to disease: {name.title()}")
        tk.Label(popup, text=f"Select symptoms that the disease '{name.title()}' commonly has:", font=("Arial", 12)).pack(pady=8)

        frame = tk.Frame(popup)
        frame.pack(fill="both", expand=True, padx=8, pady=8)
        # Use a scrollbar if many symptoms
        canvas = tk.Canvas(frame, height=350)
        sb = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas)
        canvas.create_window((0,0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        symptom_map_vars = {}
        for sym in self.all_symptoms:
            v = tk.IntVar(value=0)
            cb = tk.Checkbutton(inner, text=sym.replace("_", " ").title(), variable=v, anchor="w")
            cb.pack(fill="x", padx=6, pady=2)
            symptom_map_vars[sym] = v

        def confirm():
            if not messagebox.askyesno("Confirm", f"Add disease '{name.title()}' with selected symptoms?"):
                return
            # Create new row with selected symptom values
            new_row = {sym: int(var.get()) for sym, var in symptom_map_vars.items()}
            new_row['prognosis'] = name
            # Append to DataFrame and save
            try:
                self.df = self.df.append(new_row, ignore_index=True)
                self.df.to_csv(self.training_csv, index=False)
                # retrain model and refresh lists
                self._retrain_and_save()
                # refresh UI components
                self.diseases = sorted(list(self.le.classes_))
                self.disease_combo['values'] = self.diseases
                self._build_symptom_checkboxes()  # maintain checkboxes
                messagebox.showinfo("Success", f"Disease '{name.title()}' added.")
                popup.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Could not add disease: {e}")

        tk.Button(popup, text="Add Disease", command=confirm, bg="#66bb6a", fg="white").pack(pady=8)
        tk.Button(popup, text="Cancel", command=popup.destroy, bg="#f44336", fg="white").pack()
        popup.transient(self.main_win)
        popup.grab_set()
        popup.focus_force()

    # -------------------------
    # Add new symptom flow
    # -------------------------
    def add_new_symptom_popup(self):
        new_sym = self.new_symptom_entry.get().strip().lower().replace(" ", "_")
        if not new_sym:
            messagebox.showwarning("Input Error", "Please enter a symptom name.")
            return
        if new_sym in self.all_symptoms:
            messagebox.showwarning("Duplicate", "This symptom already exists.")
            return

        # Add new column (default 0) to df
        try:
            self.df[new_sym] = 0
            self.df.to_csv(self.training_csv, index=False)
        except Exception as e:
            messagebox.showerror("Save Error", f"Could not add symptom column to dataset: {e}")
            return

        # Show popup to mark which diseases should have this symptom (update dataset rows)
        popup = tk.Toplevel(self.main_win)
        popup.title(f"Map disease -> symptom for: {new_sym.replace('_',' ').title()}")
        tk.Label(popup, text=f"Select diseases that commonly have the symptom '{new_sym.replace('_',' ').title()}':", font=("Arial", 12)).pack(pady=8)

        frame = tk.Frame(popup)
        frame.pack(fill="both", expand=True, padx=8, pady=8)
        canvas = tk.Canvas(frame, height=350)
        sb = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas)
        canvas.create_window((0,0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        disease_vars = {}
        # Build intvars to select diseases
        for d in self.diseases:
            v = tk.IntVar(value=0)
            cb = tk.Checkbutton(inner, text=d.title(), variable=v, anchor="w")
            cb.pack(fill="x", padx=6, pady=2)
            disease_vars[d] = v

        def confirm():
            if not messagebox.askyesno("Confirm", f"Add symptom '{new_sym.replace('_',' ').title()}' and map to selected diseases?"):
                return
            # For each selected disease, set the new_sym column to 1 in rows with that prognosis
            try:
                for disease, var in disease_vars.items():
                    if var.get() == 1:
                        self.df.loc[self.df['prognosis'] == disease, new_sym] = 1
                # Save
                self.df.to_csv(self.training_csv, index=False)
                # retrain and refresh
                self._retrain_and_save()
                # update lists and checkboxes
                self.all_symptoms = sorted([c for c in self.df.columns if c != 'prognosis'])
                self._build_symptom_checkboxes()
                messagebox.showinfo("Success", f"Symptom '{new_sym.replace('_',' ').title()}' added and mapped.")
                popup.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Could not map symptom: {e}")

        tk.Button(popup, text="Add Symptom and Map", command=confirm, bg="#42a5f5", fg="white").pack(pady=8)
        tk.Button(popup, text="Cancel", command=popup.destroy, bg="#f44336", fg="white").pack()
        popup.transient(self.main_win)
        popup.grab_set()
        popup.focus_force()

    # -------------------------
    # History viewer (Treeview)
    # -------------------------
    def show_history(self):
        win = tk.Toplevel(self.main_win)
        win.title("Prediction History")
        win.geometry("900x500")

        if not os.path.exists(self.predict_file):
            messagebox.showinfo("No History", "No prediction history found yet.")
            return

        try:
            df = pd.read_csv(self.predict_file, dtype=str)
        except Exception as e:
            messagebox.showerror("Error", f"Could not load history: {e}")
            return

        cols = list(df.columns)
        tree = ttk.Treeview(win, columns=cols, show="headings")
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=max(120, min(300, int(900/len(cols)))))

        # Add scrollbar
        sb = ttk.Scrollbar(win, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        # Insert rows
        for _, row in df.iterrows():
            values = [str(row.get(c, "")) for c in cols]
            tree.insert("", "end", values=values)

        # Buttons: export or clear
        btn_frame = tk.Frame(win)
        btn_frame.pack(fill="x", pady=6)
        def export_csv():
            from tkinter.filedialog import asksaveasfilename
            path = asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
            if path:
                try:
                    df.to_csv(path, index=False)
                    messagebox.showinfo("Exported", f"History exported to {path}")
                except Exception as e:
                    messagebox.showerror("Export Error", f"Could not export: {e}")

        def clear_history():
            if not messagebox.askyesno("Confirm", "Delete all prediction history?"):
                return
            try:
                os.remove(self.predict_file)
                messagebox.showinfo("Cleared", "Prediction history deleted.")
                win.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Could not delete history: {e}")

        tk.Button(btn_frame, text="Export CSV", command=export_csv, bg="#42a5f5", fg="white").pack(side="left", padx=6)
        tk.Button(btn_frame, text="Clear History", command=clear_history, bg="#e57373", fg="white").pack(side="left", padx=6)

# -------------------------
# Run app when module executed
# -------------------------
if __name__ == "__main__":
    app = SymptomSenseApp()
    tk.mainloop()
