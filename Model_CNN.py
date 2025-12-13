from tensorflow.keras.models import load_model
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
from tensorflow.keras.preprocessing import image
from PIL import Image
import numpy as np

model_damage = load_model('damage_finalv1.keras')
model_severity = load_model('severity.keras')

def prediction(img):
    severity = None
    damage = None
    severity_score = 0
    probabilities_score = 0
    try:
        #Preprocess the Image input
        # img = image.load_img(img,target_size = (244,244))
        img = Image.open(img)
        img = img.resize((224,224))
        img_array = image.img_to_array(img)
        img_array = np.expand_dims(img_array, axis = 0)
        img_array = preprocess_input(img_array)

        severity_classes = ['Minor','Moderate','Severe']
        damage_types = ['Ceiling Stains','Crack']

        threshold_severity = 0.5
        damage_types_threshold = 0.7

        #Getting the predictions scores
        #Severity
        predictions_severity = model_severity.predict(img_array)
        scores_severity = predictions_severity[0]

        predicted_index_severity = np.argmax(scores_severity)
        predicted_score_severity = scores_severity[predicted_index_severity]
        print(1)
        print(predicted_score_severity)
        if predicted_score_severity > threshold_severity:
            predicted_class = severity_classes[predicted_index_severity]
            severity = predicted_class
            severity_score = float((predictions_severity[0][0] * 33 + predictions_severity[0][1] * 66 + predictions_severity[0][2] * 100) / 100)
            print(2)
        else:
            severity = 'Unkown'
            severity_score = 'Unkown'
            print(3)
        print(1)
        print(severity)
        print(severity_score)
        #Getting the damage type
        predicttion_damage = model_damage.predict(img_array)
        scores_damage = predicttion_damage[0]

        predicted_index_damage = np.argmax(scores_damage)
        predicted_score_damage = scores_damage[predicted_index_damage]
        print(1)
        if predicted_score_damage > damage_types_threshold:
            predicted_class = damage_types[predicted_index_damage]
            damage = predicted_class
            probabilities_score = float(predicted_score_damage)
            print(2)
        else:
            damage = "Unkown"
            probabilities_score = "Unkown"
            print(3)
        print(damage)
        print(probabilities_score)
        print(1)
        return damage,probabilities_score,severity,severity_score
    except Exception as e:
        print(e)