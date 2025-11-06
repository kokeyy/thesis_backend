from threading import current_thread
import joblib
import cv2
import numpy as np
from skimage.feature import hog

#Loading the Model of SVM:
loaded_svm = joblib.load('Image_Classification_Model/svm_model.joblib')
loaded_pca = joblib.load('Image_Classification_Model/pca_object.joblib')

label_maps = {0: 'Ceiling Stains Minor', 1: 'Ceiling Stains Moderate', 2: 'Ceiling Stains Severe', 3: 'Crack Minor', 4: 'Crack Moderate', 5: 'Crack Severe', 6: 'Exposed Wires Minor', 7: 'Exposed Wires Moderate', 8: 'Exposed Wires Severe', 9: 'Fallen Tree Minor', 10: 'Fallen Tree Moderate', 11: 'Fallen Tree Severe', 12: 'Gutter Damage Minor', 13: 'Gutter Damage Moderate', 14: 'Gutter Damage Severe', 15: 'Minor Potholes', 16: 'Minor Roof Damage', 17: 'Minor Sign Damage', 18: 'Moderate Potholes', 19: 'Moderate Roof Damage', 20: 'Moderate Sign Damage', 21: 'Potholes Severe', 22: 'Roof Damage Severe', 23: 'Severe Sign Damage'}

class_names = ['Ceiling Stains Minor', 'Ceiling Stains Moderate', 'Ceiling Stains Severe', 'Crack Minor', 'Crack Moderate', 'Crack Severe', 'Exposed Wires Minor', 'Exposed Wires Moderate', 'Exposed Wires Severe', 'Fallen Tree Minor', 'Fallen Tree Moderate', 'Fallen Tree Severe', 'Gutter Damage Minor', 'Gutter Damage Moderate', 'Gutter Damage Severe', 'Minor Potholes', 'Minor Roof Damage', 'Minor Sign Damage', 'Moderate Potholes', 'Moderate Roof Damage', 'Moderate Sign Damage', 'Potholes Severe', 'Roof Damage Severe', 'Severe Sign Damage']

# Function to extract HOG features for a single image
def extract_single_hog_feature(image):
    # Updated parameters to match the training phase
    hog_feat = hog(image, pixels_per_cell=(16, 16), cells_per_block=(3, 3), feature_vector=True,channel_axis=2)
    return hog_feat

# Function to preprocess a single image
def preprocess_image(image_path, image_size=(64, 64)):
    # convert bytes -> numpy array
    np_arr = np.frombuffer(image_path.read(), np.uint8)

    img = cv2.imdecode(np_arr, cv2.IMREAD_GRAYSCALE)
    img = cv2.equalizeHist(img)#for lightning issue
    if img is None:
        print(f"Error: Could not load image from {image_path}")
        return None
    img_resized = cv2.resize(img, (image_size[0], image_size[1]))#Resizing the image
    img_resized = cv2.cvtColor(img_resized,cv2.COLOR_GRAY2RGB)
    return img_resized

# def prediction(image):
#     #preprocessing
#     preprocessed_image = preprocess_image(image)
#     # Extract HOG features + PCA
#     hog_features = extract_single_hog_feature(preprocessed_image).reshape(1, -1)
#     hog_features_pca = loaded_pca.transform(hog_features)

#     # Prediction + confidence
#     predicted_label_index = loaded_svm.predict(hog_features_pca)[0]
#     probabilities = loaded_svm.predict_proba(hog_features_pca)[0]

#     # only the top confidence
#     confidence_score = np.max(probabilities) * 100

#     predicted_class_name = label_maps[predicted_label_index]

#     return predicted_class_name, confidence_score


# def prediction(image):
#     # Step 1: Preprocess image
#     preprocessed_image = preprocess_image(image)
#     hog_features = extract_single_hog_feature(preprocessed_image).reshape(1, -1)
#     hog_features_pca = loaded_pca.transform(hog_features)

#     # Step 2: Predict with SVM
#     predicted_label_index = loaded_svm.predict(hog_features_pca)[0]
#     probabilities = loaded_svm.predict_proba(hog_features_pca)[0]

#     # Step 3: Get confidence
#     confidence_score = np.max(probabilities) * 100
#     predicted_class_name = label_maps[predicted_label_index]

#     # Step 4: Define severity weight mapping
#     # (Minor = 33, Moderate = 66, Severe = 100)
#     severity_weights = {
#         "Minor": 33,
#         "Moderate": 66,
#         "Severe": 100
#     }

#     # Step 5: Identify all severity-related probabilities
#     # e.g., "Crack Minor", "Crack Moderate", "Crack Severe"
#     severity_score = 0
#     total_prob = 0
#     for cls_name, prob in zip(class_names, probabilities):
#         for severity in severity_weights:
#             if severity in cls_name:
#                 severity_score += prob * severity_weights[severity]
#                 total_prob += prob

#     # Step 6: Normalize score if needed
#     if total_prob > 0:
#         severity_score = severity_score / total_prob
#     severity_score = round(severity_score, 2)

#     return predicted_class_name, confidence_score, severity_score

def prediction(image):
    # Step 1: Preprocess image
    preprocessed_image = preprocess_image(image)
    hog_features = extract_single_hog_feature(preprocessed_image).reshape(1, -1)
    hog_features_pca = loaded_pca.transform(hog_features)

    # Step 2: Predict with SVM
    predicted_label_index = loaded_svm.predict(hog_features_pca)[0]
    probabilities = loaded_svm.predict_proba(hog_features_pca)[0]

    # Step 3: Get confidence
    confidence_score = np.max(probabilities) * 100
    predicted_class_name = label_maps[predicted_label_index]

    # Step 4: Define severity weights
    severity_weights = {
        "Minor": 33,
        "Moderate": 66,
        "Severe": 100
    }

    # 🧩 Step 5: Identify damage type (e.g., "Crack", "Potholes", etc.)
    damage_type = " ".join(predicted_class_name.split()[:-1])  # removes 'Minor/Moderate/Severe'

    # 🧩 Step 6: Only include classes with the same damage type
    severity_score = 0
    total_prob = 0
    for cls_name, prob in zip(class_names, probabilities):
        if damage_type in cls_name:  # only same damage type classes
            for severity, weight in severity_weights.items():
                if severity in cls_name:
                    severity_score += prob * weight
                    total_prob += prob

    # Step 7: Normalize score
    if total_prob > 0:
        severity_score = severity_score / total_prob
    severity_score = round(severity_score, 2)

    return predicted_class_name, confidence_score, severity_score
