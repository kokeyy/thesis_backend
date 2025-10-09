from inference_sdk import InferenceHTTPClient

client = InferenceHTTPClient(
    api_url="https://serverless.roboflow.com",
    api_key="DWFToNzm6BYOFx31CvMx"
)

result = client.run_workflow(
    workspace_name="projects-lkhtb",
    workflow_id="detect-count-and-visualize",
    images={
        "image": "Image_sample/sample.jpg"
    },
    use_cache=True # cache workflow definition for 15 minutes
)

print(result)
