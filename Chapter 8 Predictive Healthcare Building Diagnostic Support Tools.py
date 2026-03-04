
# =========================
# Section 8.1: Bridging Python and Medical Imaging
# =========================
import pydicom
import numpy as np
import matplotlib.pyplot as plt

def load_and_prep_dicom(file_path):
    # Load the DICOM file using pydicom
    medical_scan = pydicom.dcmread(file_path)
    
    # Extract patient metadata (anonymized for safety)
    patient_id = medical_scan.PatientID
    modality = medical_scan.Modality # e.g., 'CT', 'MR', 'CR'
    
    # Extract the raw pixel array
    raw_pixels = medical_scan.pixel_array
    
    # Normalize the pixel values to a 0-1 range for machine learning
    normalized_pixels = (raw_pixels - np.min(raw_pixels)) / (np.max(raw_pixels) - np.min(raw_pixels))
    
    print(f"Loaded {modality} scan for Patient {patient_id}")
    print(f"Image shape: {normalized_pixels.shape}")
    
    return normalized_pixels

# Example usage (assuming 'sample_chest_xray.dcm' exists locally)
# image_data = load_and_prep_dicom('sample_chest_xray.dcm')


# =========================
# Section 8.2: Training Machine Learning Models for Disease Prediction
# =========================
import torch
import torch.nn as nn
import torch.nn.functional as F

class DiagnosticCNN(nn.Module):
    def __init__(self):
        super(DiagnosticCNN, self).__init__()
        # First convolutional layer: detects basic edges and textures
        self.conv1 = nn.Conv2d(in_channels=1, out_channels=16, kernel_size=3, padding=1)
        # Second convolutional layer: detects complex shapes
        self.conv2 = nn.Conv2d(in_channels=16, out_channels=32, kernel_size=3, padding=1)
        
        # Pooling layer to reduce spatial dimensions
        self.pool = nn.MaxPool2d(kernel_size=2, stride=2)
        
        # Fully connected layers for final classification
        # Note: 64x64 is an assumed input size after pooling
        self.fc1 = nn.Linear(32 * 64 * 64, 128)
        self.fc2 = nn.Linear(128, 1) # Outputting a single probability score

    def forward(self, x):
        # Apply convolution, activation (ReLU), and pooling
        x = self.pool(F.relu(self.conv1(x)))
        x = self.pool(F.relu(self.conv2(x)))
        
        # Flatten the 3D tensor into a 1D array for the linear layers
        x = x.view(-1, 32 * 64 * 64)
        
        # Pass through fully connected layers with Sigmoid activation for probability
        x = F.relu(self.fc1(x))
        x = torch.sigmoid(self.fc2(x))
        return x

# Initialize the model
model = DiagnosticCNN()
print("Model architecture initialized successfully.")

# =========================
# Section 8.3: Evaluating Model Accuracy and Avoiding False Negatives
# =========================
from sklearn.metrics import confusion_matrix, classification_report
import seaborn as sns
import matplotlib.pyplot as plt

def evaluate_clinical_model(y_true, y_pred_probs, threshold=0.5):
    # Convert probabilities to binary predictions based on a threshold
    y_pred = [1 if prob >= threshold else 0 for prob in y_pred_probs]
    
    # Generate the classification report (Precision, Recall, F1-Score)
    print("Clinical Evaluation Report:")
    print(classification_report(y_true, y_pred, target_names=['Healthy', 'Pathology']))
    
    # Generate the Confusion Matrix
    cm = confusion_matrix(y_true, y_pred)
    
    # Returning the matrix for potential visualization
    return cm

# Simulated data: 0 = Healthy, 1 = Pathology
actual_diagnoses = [0, 0, 1, 0, 1, 1, 0, 0, 1, 0]
model_probabilities = [0.1, 0.3, 0.8, 0.4, 0.9, 0.4, 0.2, 0.1, 0.7, 0.6]

# Lowering the threshold to 0.4 to prioritize Catching False Negatives (Recall)
matrix = evaluate_clinical_model(actual_diagnoses, model_probabilities, threshold=0.4)


# =========================
# Section 8.4: Creating a Web Interface for Physician Interaction
# =========================
# Save this as app.py and run via terminal: streamlit run app.py
import streamlit as st
import numpy as np
from PIL import Image

# Mock function representing our trained PyTorch model's inference
def predict_image(image_array):
    # In reality, this would pass the image_array to the DiagnosticCNN
    simulated_confidence = np.random.uniform(0.1, 0.9)
    return simulated_confidence

st.set_page_config(page_title="Diagnostic Support Dashboard", layout="centered")

st.title("🩺 Clinical Image Analysis Tool")
st.markdown("Upload a patient scan to generate a preliminary AI risk assessment.")

# File uploader restricted to image types
uploaded_file = st.file_uploader("Upload X-Ray or MRI...", type=["jpg", "png", "jpeg"])

if uploaded_file is not None:
    # Display the uploaded image
    image = Image.open(uploaded_file)
    st.image(image, caption='Uploaded Patient Scan', use_column_width=True)
    
    # Add a button to trigger the analysis
    if st.button("Run AI Analysis"):
        with st.spinner('Analyzing scan...'):
            # Convert image to array and run prediction
            img_array = np.array(image)
            confidence = predict_image(img_array)
            
            st.markdown("### Analysis Complete")
            if confidence > 0.5:
                st.error(f"⚠️ High Risk of Pathology detected. Confidence: {confidence:.1%}")
                st.info("Recommendation: Priority review by senior radiologist required.")
            else:
                st.success(f"✅ Low Risk. Scan appears normal. Confidence: {(1-confidence):.1%}")
