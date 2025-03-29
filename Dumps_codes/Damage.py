from inference_sdk import InferenceHTTPClient
import json

client = InferenceHTTPClient(
    api_url="https://detect.roboflow.com",
    api_key="owkOJiUTpOmypRMcKpjl"
)
#This code is for the predictions model using the roboflow model
def get_predictions(img):
    result = client.run_workflow(
        workspace_name="datasetsimages",
        workflow_id="custom-workflow-2",
        images={
            "image": img
        },
        use_cache=True # cache workflow definition for 15 minutes
    )
    
    predictions_results = result[0]['model_predictions']['predictions'][0]['class']
    if predictions_results == 'POTHOLES':
        potholes_results = {
            'predictions':predictions_results,
            'cause_to_environment': None,
            'recommendation_system':None,
        }
    elif predictions_results == 'SIGNS_DAMAGE':
        signs_damage = {
            'predictions': predictions_results,
            'cause_to_environment':None,
            'recommendation_system':None,
        }
    elif predictions_results == 'FALLEN_TREES':
        pass