import torch
from torchvision import models, transforms
from PIL import Image
import torch.nn as nn

# Load the saved model
model = models.mobilenet_v2(pretrained=True)
model.classifier[1] = nn.Linear(model.classifier[1].in_features, 1000)  # Adjust to match the original model's output units
model.load_state_dict(torch.load('damage_classifier.pth'))
model.eval()

# Create a new model with the correct final layer
new_model = models.mobilenet_v2(pretrained=True)
new_model.classifier[1] = nn.Linear(new_model.classifier[1].in_features, 2)  # Adjust to match the desired output units

# Copy the weights and biases from the loaded model to the new model
new_model.classifier[1].weight.data = model.classifier[1].weight.data[0:2]  # Copy only the first 2 output units
new_model.classifier[1].bias.data = model.classifier[1].bias.data[0:2]

# Load and preprocess the unseen image # Replace with the path to your image
def get_prediction(img):
    image = Image.open(img)
    preprocess = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])
    input_tensor = preprocess(image)
    input_batch = input_tensor.unsqueeze(0)  # Add a batch dimension

    # Perform inference
    with torch.no_grad():
        output = model(input_batch)

    # Get the predicted class
    _, predicted_class = output.max(1)

    # Map the predicted class to the class name
    class_names = ['FALLEN_TREES', 'POTHOLES', 'SIGNS_DAMAGE']  # Make sure these class names match your training data
    predicted_class_name = class_names[predicted_class.item()]
    return predicted_class_name