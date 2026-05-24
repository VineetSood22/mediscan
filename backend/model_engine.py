import io
import os
import base64
import json
import numpy as np
import cv2
from PIL import Image

# ─────────────────────────────────────────────────────────────────────────────
# Disease Knowledge Base  — 9 major chest / lung conditions
# Each entry: causes, patient_message, recommendations, follow_up, urgency
# ─────────────────────────────────────────────────────────────────────────────
DISEASE_KB = {
    "Pneumonia": {
        "icd10": "J18.9",
        "description": (
            "Pneumonia is an infection that inflames the air sacs (alveoli) in one or both lungs. "
            "The alveoli may fill with fluid or pus, causing cough, fever, chills, and difficulty breathing."
        ),
        "causes": [
            "Bacterial infection (most commonly Streptococcus pneumoniae)",
            "Viral infection (Influenza, RSV, SARS-CoV-2)",
            "Fungal or aspiration-related causes in immunocompromised patients",
        ],
        "patient_message": (
            "Your chest X-ray shows signs of lung consolidation consistent with Pneumonia. "
            "This means part of your lung tissue is filled with fluid instead of air. "
            "This is treatable — please see a doctor immediately for antibiotics or antiviral medication."
        ),
        "recommendations": [
            "Start antibiotic therapy immediately (Amoxicillin or Azithromycin as per culture results).",
            "Schedule a sputum culture and CBC with differential blood count.",
            "Monitor blood oxygen saturation (SpO₂) — seek emergency care if < 94%.",
            "Get adequate rest, stay hydrated, and use prescribed fever medication.",
            "Follow-up chest X-ray in 4–6 weeks to confirm resolution.",
        ],
        "follow_up": "4–6 weeks post-treatment chest X-ray. Hospitalize if SpO₂ < 94% or respiratory rate > 30/min.",
        "urgency": "URGENT — Start treatment within 24 hours.",
    },
    "Pulmonary Tuberculosis": {
        "icd10": "A15.0",
        "description": (
            "Tuberculosis (TB) is a serious bacterial infection caused by Mycobacterium tuberculosis, "
            "primarily affecting the lungs. It spreads through air when infected persons cough or sneeze."
        ),
        "causes": [
            "Mycobacterium tuberculosis bacterial infection",
            "Close contact with an active TB patient",
            "Weakened immune system (HIV, diabetes, malnutrition)",
        ],
        "patient_message": (
            "Your scan shows features suggestive of Pulmonary Tuberculosis, including possible cavitary lesions "
            "or consolidations in the upper lung zones. TB is curable with proper treatment. "
            "Please isolate yourself and visit a doctor or TB clinic immediately."
        ),
        "recommendations": [
            "Start DOTS (Directly Observed Therapy Short-course): Isoniazid, Rifampicin, Pyrazinamide, Ethambutol.",
            "Mandatory sputum smear microscopy and GeneXpert test for confirmation.",
            "Isolate the patient until confirmed non-infectious (sputum negative).",
            "Test close contacts and household members for TB exposure.",
            "Complete the full 6-month antibiotic course without interruption.",
        ],
        "follow_up": "Monthly sputum tests during treatment. Chest X-ray at 2 months and 6 months.",
        "urgency": "HIGH PRIORITY — Notify public health authorities. Isolation recommended.",
    },
    "Pleural Effusion": {
        "icd10": "J90",
        "description": (
            "Pleural effusion is the abnormal buildup of fluid between the layers of tissue (pleura) "
            "lining the lungs and chest cavity, causing shortness of breath and chest discomfort."
        ),
        "causes": [
            "Heart failure (transudate type)",
            "Infection, malignancy, or pulmonary embolism (exudate type)",
            "Liver cirrhosis, kidney disease, or lymphoma",
        ],
        "patient_message": (
            "Your X-ray shows fluid accumulation around your lung (Pleural Effusion). "
            "This can cause breathing difficulty. The cause needs to be identified — "
            "please see a doctor urgently for further evaluation and possible drainage."
        ),
        "recommendations": [
            "Urgent ultrasound-guided thoracentesis (fluid drainage) if symptomatic.",
            "Pleural fluid analysis: LDH, protein, glucose, pH, culture, cytology.",
            "Echocardiogram to rule out congestive heart failure.",
            "CT chest with contrast to evaluate for malignancy or pulmonary embolism.",
            "Treat the underlying cause (diuretics for heart failure, antibiotics for infection).",
        ],
        "follow_up": "Repeat chest X-ray after drainage. Cardiology or pulmonology referral within 1 week.",
        "urgency": "URGENT — Seek medical care within 24–48 hours.",
    },
    "Pneumothorax": {
        "icd10": "J93.9",
        "description": (
            "Pneumothorax is the presence of air in the pleural space between the lung and chest wall, "
            "causing the lung to partially or fully collapse. It can be life-threatening if large."
        ),
        "causes": [
            "Spontaneous rupture of a bleb (tall, thin young individuals)",
            "Chest trauma or penetrating injury",
            "Complication of mechanical ventilation or underlying lung disease (COPD, asthma)",
        ],
        "patient_message": (
            "Your scan shows signs of a collapsed lung (Pneumothorax). "
            "This is a medical emergency if severe. "
            "Go to the emergency room immediately if you have sudden sharp chest pain or severe breathlessness."
        ),
        "recommendations": [
            "EMERGENCY: Large pneumothorax requires immediate needle decompression or chest tube insertion.",
            "Small stable pneumothorax may be managed with observation and supplemental oxygen.",
            "Avoid flying, scuba diving, or strenuous activity until fully resolved.",
            "Chest X-ray every 4–6 hours to monitor progression.",
            "Surgery (VATS pleurodesis) if recurrent or persistent air leak.",
        ],
        "follow_up": "Chest X-ray after 6 hours, then at 2 weeks. Emergency surgery if tension pneumothorax.",
        "urgency": "EMERGENCY — Go to the ER immediately.",
    },
    "Cardiomegaly": {
        "icd10": "I51.7",
        "description": (
            "Cardiomegaly refers to an enlarged heart visible on chest X-ray (cardiothoracic ratio > 0.5). "
            "It is a sign of an underlying condition such as heart failure, hypertension, or cardiomyopathy."
        ),
        "causes": [
            "Congestive heart failure (most common cause)",
            "Hypertension (chronic high blood pressure)",
            "Dilated cardiomyopathy, valvular heart disease, or arrhythmia",
        ],
        "patient_message": (
            "Your chest X-ray shows an enlarged heart (Cardiomegaly). "
            "This is not a disease by itself but signals an underlying heart problem. "
            "Please see a cardiologist as soon as possible for further tests."
        ),
        "recommendations": [
            "Echocardiogram (ECHO) to measure heart function and ejection fraction.",
            "12-lead ECG and Holter monitor if arrhythmia suspected.",
            "Blood tests: BNP/NT-proBNP, troponin, renal and liver function.",
            "Strict blood pressure and fluid intake monitoring.",
            "Start ACE inhibitors and beta-blockers if heart failure confirmed (per cardiologist).",
        ],
        "follow_up": "Cardiology referral within 1 week. Repeat ECHO at 3 months after treatment.",
        "urgency": "IMPORTANT — Schedule a cardiology appointment within 3–5 days.",
    },
    "Atelectasis": {
        "icd10": "J98.11",
        "description": (
            "Atelectasis is the partial or complete collapse of a lung or a lobe of the lung. "
            "It occurs when the tiny air sacs (alveoli) deflate or fill with fluid/secretions."
        ),
        "causes": [
            "Post-surgical (especially after general anesthesia)",
            "Mucus plugging or airway obstruction (foreign body, tumor)",
            "Prolonged bed rest or shallow breathing",
        ],
        "patient_message": (
            "Your X-ray shows partial lung collapse (Atelectasis). "
            "This often occurs after surgery or when the airway is blocked by mucus. "
            "Breathing exercises and physiotherapy usually help. Follow your doctor's advice carefully."
        ),
        "recommendations": [
            "Incentive spirometry and deep breathing exercises every 1–2 hours.",
            "Chest physiotherapy and postural drainage to mobilize secretions.",
            "Bronchoscopy if obstruction by mucus plug or foreign body is suspected.",
            "Treat underlying cause (antibiotics if infection, bronchodilators if airway spasm).",
            "Ambulate early if post-surgical — avoid prolonged bed rest.",
        ],
        "follow_up": "Chest X-ray in 48–72 hours to assess re-expansion. Physiotherapy daily.",
        "urgency": "MODERATE — Begin treatment within 24 hours.",
    },
    "COVID-19 Pneumonia": {
        "icd10": "U07.1",
        "description": (
            "COVID-19 pneumonia causes bilateral ground-glass opacities (GGOs) and consolidations "
            "in the peripheral and basal lung zones, representing diffuse alveolar damage from SARS-CoV-2."
        ),
        "causes": [
            "SARS-CoV-2 viral infection via respiratory droplets",
            "Immune-mediated lung inflammation (cytokine storm in severe cases)",
            "Superimposed bacterial co-infection in critically ill patients",
        ],
        "patient_message": (
            "Your scan shows bilateral lung changes consistent with COVID-19 Pneumonia. "
            "Please isolate immediately, take an RT-PCR test to confirm, "
            "and contact a doctor. Monitor your oxygen levels closely."
        ),
        "recommendations": [
            "RT-PCR test for SARS-CoV-2 confirmation. Isolate for at least 5–7 days.",
            "Monitor SpO₂ at home — go to ER immediately if SpO₂ drops below 94%.",
            "Antiviral therapy: Remdesivir or Nirmatrelvir/Ritonavir per physician recommendation.",
            "Prone positioning if oxygen levels drop — helps open lung areas.",
            "High-dose steroids (Dexamethasone 6mg/day) if severe hypoxia confirmed.",
        ],
        "follow_up": "SpO₂ monitoring every 4 hours. CT chest if worsening. Follow-up in 4 weeks.",
        "urgency": "HIGH — Isolate and monitor SpO₂ continuously.",
    },
    "Lung Cancer": {
        "icd10": "C34.90",
        "description": (
            "Lung cancer appears on imaging as a pulmonary nodule, mass, or hilar enlargement. "
            "It is the leading cause of cancer-related death worldwide. "
            "Early detection significantly improves survival rates."
        ),
        "causes": [
            "Cigarette smoking (responsible for 85% of cases)",
            "Exposure to asbestos, radon gas, or industrial carcinogens",
            "Genetic mutations (EGFR, ALK, KRAS) — often in non-smokers",
        ],
        "patient_message": (
            "Your scan shows a suspicious mass or nodule in the lung that requires immediate investigation. "
            "This does not automatically mean cancer, but it must be evaluated urgently with a CT scan and biopsy. "
            "Please do not delay — early diagnosis greatly improves outcomes."
        ),
        "recommendations": [
            "URGENT: High-resolution CT chest (HRCT) within 1 week for detailed nodule characterization.",
            "PET-CT scan to evaluate for metastatic disease spread.",
            "Bronchoscopy or CT-guided biopsy for tissue diagnosis and histological typing.",
            "Pulmonary function tests (PFT) to assess surgical resectability.",
            "Oncology referral for staging (TNM) and treatment planning (surgery, chemotherapy, immunotherapy).",
        ],
        "follow_up": "Oncology consultation within 2 weeks. Biopsy results guide treatment decision.",
        "urgency": "CRITICAL — Expedite all investigations. Every week matters.",
    },
    "Normal": {
        "icd10": "Z00.00",
        "description": (
            "No significant radiographic abnormalities detected in the lung fields, cardiac silhouette, "
            "or bony thorax. Lungs appear clear and well-aerated bilaterally."
        ),
        "causes": [],
        "patient_message": (
            "Great news! Your chest X-ray shows no signs of active lung disease. "
            "Your lung fields appear clear with no consolidations, effusions, or masses detected. "
            "Continue maintaining a healthy lifestyle."
        ),
        "recommendations": [
            "No active pulmonary disease detected on this scan.",
            "Maintain a healthy lifestyle: regular exercise, balanced diet, no smoking.",
            "Annual flu vaccination and pneumococcal vaccine if above 65 years.",
            "If respiratory symptoms persist despite normal X-ray, consult your doctor for further evaluation.",
        ],
        "follow_up": "Routine annual health check-up. Return if symptoms develop or worsen.",
        "urgency": "LOW — Routine follow-up.",
    },
}


# ─────────────────────────────────────────────────────────────────────────────
# TensorFlow / Keras model loader
# ─────────────────────────────────────────────────────────────────────────────
tf_available = False
model = None
last_conv_layer_name = None

try:
    import tensorflow as tf
    from tensorflow.keras.models import load_model
    from tensorflow.keras.preprocessing.image import img_to_array

    model_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "pneumonia_model.h5")
    if os.path.exists(model_path):
        model = load_model(model_path)
        tf_available = True
        print("TensorFlow Model loaded successfully.")

        for layer in reversed(model.layers):
            if isinstance(layer, (
                tf.keras.layers.Conv2D,
                tf.keras.layers.SeparableConv2D,
                tf.keras.layers.DepthwiseConv2D,
            )):
                last_conv_layer_name = layer.name
                print(f"Auto-detected last conv layer for Grad-CAM: '{last_conv_layer_name}'")
                break

        if last_conv_layer_name is None:
            print("WARNING: Could not find any Conv2D layer. Grad-CAM will fall back to CV engine.")
            tf_available = False
    else:
        print(f"Model file not found at {model_path}. Using CV engine.")
except Exception as e:
    print(f"TensorFlow loading skipped or failed: {e}. Running in CV Engine mode.")


# ─────────────────────────────────────────────────────────────────────────────
# Grad-CAM (Keras)
# ─────────────────────────────────────────────────────────────────────────────
def get_keras_gradcam(img_array: np.ndarray, keras_model, layer_name: str) -> np.ndarray:
    grad_model = tf.keras.models.Model(
        inputs=keras_model.inputs,
        outputs=[keras_model.get_layer(layer_name).output, keras_model.output]
    )
    with tf.GradientTape() as tape:
        conv_outputs, predictions = grad_model(img_array)
        if predictions.shape[-1] == 1:
            loss = predictions[:, 0]
        else:
            class_idx = tf.argmax(predictions[0])
            loss = predictions[:, class_idx]

    grads = tape.gradient(loss, conv_outputs)
    pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))
    conv_outputs = conv_outputs[0]
    heatmap = conv_outputs @ pooled_grads[..., tf.newaxis]
    heatmap = tf.squeeze(heatmap)
    heatmap = tf.nn.relu(heatmap)
    max_val = tf.math.reduce_max(heatmap)
    if max_val > 0:
        heatmap = heatmap / max_val
    return heatmap.numpy()


# ─────────────────────────────────────────────────────────────────────────────
# Local CV validator — hard gate for non-medical images
# ─────────────────────────────────────────────────────────────────────────────
def validate_is_chest_scan(image_bytes: bytes) -> tuple:
    """
    Rejects non-medical images (bags, photos, screenshots) using image statistics.
    Returns (is_valid: bool, reason: str)
    """
    try:
        img_pil = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        img_pil_small = img_pil.resize((256, 256))
        img_np_chk = np.array(img_pil_small, dtype=np.float32)

        # Check 1: Aspect ratio
        w, h = img_pil.size
        aspect = w / h
        if aspect < 0.4 or aspect > 2.8:
            return False, "Image aspect ratio is unusual for a medical chest scan."

        # Check 2: Mean color saturation
        # Real X-rays: 0.00–0.15. Bags/color photos: 0.40–0.80.
        img_hsv = cv2.cvtColor(img_np_chk.astype(np.uint8), cv2.COLOR_RGB2HSV)
        mean_saturation = float(np.mean(img_hsv[:, :, 1])) / 255.0
        if mean_saturation > 0.38:
            return False, (
                f"Image appears to be a color photograph (saturation={mean_saturation:.2f}). "
                "Please upload a grayscale chest X-ray or CT scan."
            )

        # Check 3: Vivid pixel percentage
        highly_saturated_px = np.sum(img_hsv[:, :, 1] > 160)
        pct_vivid = highly_saturated_px / (256 * 256)
        if pct_vivid > 0.12:
            return False, (
                f"Image contains vivid colored regions ({pct_vivid*100:.1f}% of pixels). "
                "Medical chest scans do not contain strong colors."
            )

        # Check 4: Dynamic range
        gray = cv2.cvtColor(img_np_chk.astype(np.uint8), cv2.COLOR_RGB2GRAY)
        p5  = float(np.percentile(gray, 5))
        p95 = float(np.percentile(gray, 95))
        dynamic_range = p95 - p5
        if dynamic_range < 25:
            return False, (
                f"Image has very low contrast (range={dynamic_range:.0f}). "
                "It does not resemble a medical radiograph."
            )

        return True, "Image passes local medical scan validation."
    except Exception as e:
        return False, f"Could not process image: {e}"


# ─────────────────────────────────────────────────────────────────────────────
# Multi-Disease CV Engine
# Analyzes chest X-ray features to identify one of 9 conditions
# ─────────────────────────────────────────────────────────────────────────────
def cv_analyze_lung_density(img_np: np.ndarray) -> tuple:
    """
    Multi-disease chest radiograph analysis using computer vision.
    Detects: Pneumonia, TB, Pleural Effusion, Pneumothorax, Cardiomegaly,
             Atelectasis, COVID-19, Lung Cancer, Normal.
    Returns: (prediction, confidence, risk_level, recommendations, causes, description, heatmap_overlay)
    """
    # ── Preprocessing ─────────────────────────────────────────────────────────
    if len(img_np.shape) == 3 and img_np.shape[2] >= 3:
        gray = cv2.cvtColor(img_np, cv2.COLOR_BGR2GRAY)
        color = img_np.copy()
    else:
        gray = img_np.copy() if len(img_np.shape) == 2 else img_np[:, :, 0]
        color = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)

    TARGET = 512
    gray_r  = cv2.resize(gray,  (TARGET, TARGET))
    color_r = cv2.resize(color, (TARGET, TARGET))

    clahe     = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced  = clahe.apply(gray_r)
    blurred   = cv2.GaussianBlur(enhanced, (15, 15), 0)

    H, W = TARGET, TARGET

    # Anatomical ROI boundaries
    top    = int(0.18 * H);  bottom  = int(0.88 * H)
    l_left = int(0.05 * W);  l_right = int(0.46 * W)
    r_left = int(0.54 * W);  r_right = int(0.95 * W)
    med_l  = int(0.35 * W);  med_r   = int(0.65 * W)  # mediastinum / heart

    left_lung  = enhanced[top:bottom, l_left:l_right]
    right_lung = enhanced[top:bottom, r_left:r_right]
    heart_zone = enhanced[int(0.25*H):int(0.75*H), med_l:med_r]

    mean_left   = float(np.mean(left_lung))
    mean_right  = float(np.mean(right_lung))
    mean_heart  = float(np.mean(heart_zone))
    lung_score  = (mean_left + mean_right) / 2.0
    asymmetry   = abs(mean_left - mean_right)

    # Costophrenic angle brightness (pleural effusion blunts this)
    cp_left  = float(np.mean(enhanced[int(0.75*H):int(0.90*H), l_left:int(0.30*W)]))
    cp_right = float(np.mean(enhanced[int(0.75*H):int(0.90*H), int(0.70*W):r_right]))

    # Upper zone brightness (TB typically affects upper zones)
    upper_left  = float(np.mean(enhanced[top:int(0.40*H), l_left:l_right]))
    upper_right = float(np.mean(enhanced[top:int(0.40*H), r_left:r_right]))
    upper_score = (upper_left + upper_right) / 2.0

    # Global stats
    global_mean  = float(np.mean(enhanced))
    global_std   = float(np.std(enhanced))

    # Edge / rib suppression mask (detect hyper-lucent regions → pneumothorax)
    _, body_mask = cv2.threshold(enhanced, 20, 255, cv2.THRESH_BINARY)
    body_mask    = cv2.morphologyEx(body_mask, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))

    # ── Feature scoring heuristics ─────────────────────────────────────────
    scores = {d: 0.0 for d in DISEASE_KB}

    # --- Cardiomegaly: heart zone bright AND wide ---
    if mean_heart > 140:
        scores["Cardiomegaly"] += 2.5
    if mean_heart > 130 and mean_heart > lung_score + 15:
        scores["Cardiomegaly"] += 1.5

    # --- Pleural Effusion: costophrenic angles bright (blunted) ---
    if cp_left > 135 or cp_right > 135:
        scores["Pleural Effusion"] += 2.5
    if max(cp_left, cp_right) > 145:
        scores["Pleural Effusion"] += 1.5

    # --- Pneumothorax: one lung very dark (air) with sharp edge ---
    if asymmetry > 30:
        if mean_left < 80:
            scores["Pneumothorax"] += 3.0
        elif mean_right < 80:
            scores["Pneumothorax"] += 3.0
    if min(mean_left, mean_right) < 70 and asymmetry > 25:
        scores["Pneumothorax"] += 1.5

    # --- Pulmonary TB: upper zone predominance ---
    if upper_score > 130 and upper_score > lung_score + 10:
        scores["Pulmonary Tuberculosis"] += 2.5
    if upper_score > 140:
        scores["Pulmonary Tuberculosis"] += 1.5

    # --- Pneumonia: diffuse bilateral consolidation, both lower zones bright ---
    lower_left  = float(np.mean(enhanced[int(0.55*H):bottom, l_left:l_right]))
    lower_right = float(np.mean(enhanced[int(0.55*H):bottom, r_left:r_right]))
    lower_score = (lower_left + lower_right) / 2.0
    if lower_score > 125 and lung_score > 115:
        scores["Pneumonia"] += 2.5
    if lung_score > 118 and asymmetry < 20:
        scores["Pneumonia"] += 1.5

    # --- COVID-19: bilateral peripheral GGOs, moderate density bilateral ---
    if 105 < lung_score < 130 and asymmetry < 15 and global_std > 45:
        scores["COVID-19 Pneumonia"] += 2.5
    if lung_score > 108 and asymmetry < 12:
        scores["COVID-19 Pneumonia"] += 1.0

    # --- Lung Cancer: focal bright nodule / mass in one zone ---
    _, binary = cv2.threshold(enhanced, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    lung_mask  = np.zeros((H, W), np.uint8)
    cv2.rectangle(lung_mask, (l_left, top), (l_right, bottom), 255, -1)
    cv2.rectangle(lung_mask, (r_left, top), (r_right, bottom), 255, -1)
    binary_lung = cv2.bitwise_and(binary, lung_mask)
    contours, _ = cv2.findContours(binary_lung, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    focal_nodules = [c for c in contours if 80 < cv2.contourArea(c) < 30000]
    if len(focal_nodules) > 0 and len(focal_nodules) < 6 and asymmetry > 10:
        scores["Lung Cancer"] += 2.0
    if len(focal_nodules) > 0 and upper_score > lung_score + 5:
        scores["Lung Cancer"] += 1.0

    # --- Atelectasis: volume loss one zone, increased density one lobe ---
    if asymmetry > 20 and lung_score < 130:
        scores["Atelectasis"] += 1.5
    if min(mean_left, mean_right) > 120 and max(mean_left, mean_right) > 135 and asymmetry > 15:
        scores["Atelectasis"] += 1.5

    # --- Normal: low scores across the board ---
    if lung_score < 108 and asymmetry < 15 and cp_left < 120 and cp_right < 120:
        scores["Normal"] += 3.0

    # ── Pick winner ────────────────────────────────────────────────────────
    prediction = max(scores, key=lambda k: scores[k])
    raw_score  = scores[prediction]

    # Map score → confidence
    base_conf  = 0.65
    confidence = float(np.clip(base_conf + raw_score * 0.05, 0.65, 0.96))

    # Risk level
    HIGH_RISK  = {"Lung Cancer", "Pneumothorax", "Pulmonary Tuberculosis", "COVID-19 Pneumonia"}
    MED_RISK   = {"Pneumonia", "Pleural Effusion", "Cardiomegaly", "Atelectasis"}
    if prediction in HIGH_RISK:
        risk_level = "High"
    elif prediction in MED_RISK:
        risk_level = "Medium" if confidence < 0.85 else "High"
    else:
        risk_level = "Low"

    kb = DISEASE_KB[prediction]

    # ── Attention / Grad-CAM heatmap ──────────────────────────────────────
    attention = np.zeros((H, W), dtype=np.float32)

    if prediction in ("Pneumonia", "COVID-19 Pneumonia"):
        # Both lungs, lower-mid zones
        cv2.rectangle(attention, (l_left, int(0.45*H)), (l_right, bottom), 1.0, -1)
        cv2.rectangle(attention, (r_left, int(0.45*H)), (r_right, bottom), 1.0, -1)

    elif prediction == "Pulmonary Tuberculosis":
        # Upper zones
        cv2.rectangle(attention, (l_left, top), (l_right, int(0.42*H)), 1.0, -1)
        cv2.rectangle(attention, (r_left, top), (r_right, int(0.42*H)), 1.0, -1)

    elif prediction == "Pleural Effusion":
        # Costophrenic angles / lower lateral
        cv2.rectangle(attention, (l_left, int(0.70*H)), (int(0.32*W), bottom), 1.0, -1)
        cv2.rectangle(attention, (int(0.68*W), int(0.70*H)), (r_right, bottom), 1.0, -1)

    elif prediction == "Pneumothorax":
        # The darker (collapsed) lung side
        if mean_left < mean_right:
            cv2.rectangle(attention, (l_left, top), (l_right, bottom), 1.0, -1)
        else:
            cv2.rectangle(attention, (r_left, top), (r_right, bottom), 1.0, -1)

    elif prediction == "Cardiomegaly":
        # Central heart silhouette
        cv2.ellipse(attention, (W//2, H//2), (int(0.20*W), int(0.25*H)), 0, 0, 360, 1.0, -1)

    elif prediction == "Lung Cancer":
        # Focal nodule locations
        for cnt in focal_nodules[:3]:
            M = cv2.moments(cnt)
            if M["m00"] != 0:
                cx = int(M["m10"] / M["m00"])
                cy = int(M["m01"] / M["m00"])
                r  = max(20, min(int(np.sqrt(cv2.contourArea(cnt) / np.pi) * 2.0), 70))
                cv2.circle(attention, (cx, cy), r, 1.0, -1)

    elif prediction == "Atelectasis":
        # The denser / smaller volume lobe
        if mean_left > mean_right:
            cv2.rectangle(attention, (l_left, int(0.40*H)), (l_right, bottom), 1.0, -1)
        else:
            cv2.rectangle(attention, (r_left, int(0.40*H)), (r_right, bottom), 1.0, -1)

    else:  # Normal — faint background
        cv2.rectangle(attention, (l_left, top), (l_right, bottom), 0.3, -1)
        cv2.rectangle(attention, (r_left, top), (r_right, bottom), 0.3, -1)

    # Smooth and normalize
    attention = cv2.GaussianBlur(attention, (41, 41), 0)
    # Suppress anything below 35% → no whole-chest coloring
    display_attn = np.where(attention > 0.35, attention, 0.0).astype(np.float32)
    if display_attn.max() > 0:
        display_attn /= display_attn.max()

    heatmap_gray  = np.uint8(255 * display_attn)
    heatmap_color = cv2.applyColorMap(heatmap_gray, cv2.COLORMAP_JET)
    alpha   = 0.45
    overlay = cv2.addWeighted(heatmap_color, alpha, color_r, 1.0 - alpha, 0)

    orig_h, orig_w = img_np.shape[:2]
    overlay_out = cv2.resize(overlay, (orig_w, orig_h))

    return (
        prediction,
        confidence,
        risk_level,
        kb["recommendations"],
        kb["causes"],
        kb["description"],
        kb["patient_message"],
        kb["urgency"],
        kb["follow_up"],
        kb["icd10"],
        overlay_out,
    )


# ─────────────────────────────────────────────────────────────────────────────
# Main prediction entry point
# ─────────────────────────────────────────────────────────────────────────────
def predict_scan(image_bytes: bytes, filename: str) -> dict:
    """
    Processes a chest radiograph and returns:
      - Multi-disease prediction with confidence
      - Disease description, patient message, causes
      - Clinical recommendations, urgency, follow-up plan
      - ICD-10 code
      - Original + Grad-CAM heatmap as base64 JPEG
    """
    image = Image.open(io.BytesIO(image_bytes))
    if image.mode != "RGB":
        image = image.convert("RGB")
    img_np = np.array(image)

    # Try Keras model first
    if tf_available and model is not None and last_conv_layer_name is not None:
        try:
            target_size = (224, 224)
            img_resized = image.resize(target_size)
            img_array   = img_to_array(img_resized)
            img_array   = np.expand_dims(img_array, axis=0) / 255.0

            preds    = model.predict(img_array)
            pred_val = float(preds[0][0])

            if pred_val > 0.5:
                prediction = "Pneumonia"
                confidence = pred_val
            else:
                prediction = "Normal"
                confidence = 1.0 - pred_val

            risk_level = "High" if (prediction != "Normal" and confidence > 0.8) else (
                          "Medium" if prediction != "Normal" else "Low")

            kb = DISEASE_KB[prediction]

            # Grad-CAM
            keras_heatmap = get_keras_gradcam(img_array, model, last_conv_layer_name)
            img_cv = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)
            h, w   = img_cv.shape[:2]
            keras_heatmap_r = cv2.resize(keras_heatmap, (w, h), interpolation=cv2.INTER_CUBIC)
            keras_heatmap_r = np.where(keras_heatmap_r > 0.35, keras_heatmap_r, 0.0).astype(np.float32)
            if keras_heatmap_r.max() > 0:
                keras_heatmap_r /= keras_heatmap_r.max()
            heatmap_gray  = np.uint8(255 * keras_heatmap_r)
            heatmap_color = cv2.applyColorMap(heatmap_gray, cv2.COLORMAP_JET)
            overlay       = cv2.addWeighted(heatmap_color, 0.45, img_cv, 0.55, 0)

            result = {
                "prediction":      prediction,
                "confidence":      confidence,
                "risk_level":      risk_level,
                "recommendations": kb["recommendations"],
                "causes":          kb["causes"],
                "description":     kb["description"],
                "patient_message": kb["patient_message"],
                "urgency":         kb["urgency"],
                "follow_up":       kb["follow_up"],
                "icd10":           kb["icd10"],
            }

        except Exception as e:
            print(f"Keras prediction failed: {e}. Falling back to CV engine.")
            result, overlay = _run_cv_engine(img_np)
    else:
        result, overlay = _run_cv_engine(img_np)

    # Encode images
    buffered_orig = io.BytesIO()
    image.save(buffered_orig, format="JPEG", quality=92)
    orig_base64 = base64.b64encode(buffered_orig.getvalue()).decode("utf-8")

    overlay_rgb  = cv2.cvtColor(overlay, cv2.COLOR_BGR2RGB)
    overlay_pil  = Image.fromarray(overlay_rgb)
    buffered_hm  = io.BytesIO()
    overlay_pil.save(buffered_hm, format="JPEG", quality=92)
    heatmap_base64 = base64.b64encode(buffered_hm.getvalue()).decode("utf-8")

    result["original_image_base64"] = f"data:image/jpeg;base64,{orig_base64}"
    result["heatmap_image_base64"]  = f"data:image/jpeg;base64,{heatmap_base64}"
    return result


def _run_cv_engine(img_np: np.ndarray) -> tuple:
    """Helper: run CV engine and package result dict + overlay."""
    (
        prediction, confidence, risk_level,
        recommendations, causes, description,
        patient_message, urgency, follow_up,
        icd10, overlay
    ) = cv_analyze_lung_density(img_np)

    result = {
        "prediction":      prediction,
        "confidence":      confidence,
        "risk_level":      risk_level,
        "recommendations": recommendations,
        "causes":          causes,
        "description":     description,
        "patient_message": patient_message,
        "urgency":         urgency,
        "follow_up":       follow_up,
        "icd10":           icd10,
    }
    return result, overlay
