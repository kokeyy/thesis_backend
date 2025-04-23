from flask import request,jsonify
from Damage_classifier import get_prediction
from config import app, db
from werkzeug.utils import secure_filename
from models import Contact, Recommendation, post_final_v2
import json
import os
import cloudinary
import cloudinary.uploader
import cloudinary.api
from cloudinary.utils import cloudinary_url
import random

#Rework for cloud service (Cloudinary)
# Configuration       
cloudinary.config( 
    cloud_name = "dp2eydevh", 
    api_key = "943527338934237", 
    api_secret = "lljW57c-yf-x8sYN-3leM_Hz140",
    secure=True
)
#------------------------------------------
#Still needs some adjustment for sending data
#This is for the home screen
@app.route('/', methods = ['GET'])
def get_post():
    posted = post_final_v2.query.all()
    return jsonify([p.to_json() for p in posted])
#------------------------------------------
@app.route('/get_predictions',methods = ['GET'])
def get_predictions():
    if (request.files['image']):
        file = request.files['image']
        result = get_prediction(file)

        information = Recommendation.query.filter_by(damage_category = result).first()
        return jsonify({
            'result':result,
            'Recommendation': json.loads(information.Recommendation),
            'Possible Cause': json.loads(information.Possible_Cause)
            }),200
    else:
        return 'No file upload',400
#------------------------------------------
#This is for define datasets or scope of the datasets
@app.route('/add_recommendation/<string:damage>',methods = ['PUT'])
def add_recommendations(damage):
    data = request.json
    information = Recommendation.query.filter_by(damage_category = damage).first()
    if not information or not data.get('recommendation'):
        return jsonify({'message':'There is no data was found'}),400

    information_current_recommendation = json.loads(information.Recommendation)
    information_current_recommendation.append(data.get('recommendation'))
    information.Recommendation = json.dumps(information_current_recommendation)

    db.session.commit()
    return jsonify({'message':'has been addded'}),200
#------------------------------------------
#New Version of uploading image
#This is working need improvement if needed
@app.route('/new_data',methods = {'POST'})
def new_version_data():
    folders = cloudinary.api.subfolders("New_Data_for_training")
    all_folders = [folders['folders'][x]['name'] for x in range(len(folders['folders']))]
    image = request.files['image']
    New_recommendation = request.form.get('Recommendation')
    name = request.form.get('name')
    causes = request.form.get('Possible Cause')
    folder_path =f'New_Data_for_training/{name}'
    if New_recommendation and name and image and causes:
        if name in all_folders:
            #if the name is in the list only add it in the cloud in that specific name
            cloudinary.uploader.upload(image,
                                       folder = folder_path,
                                       public_id = image.filename,
                                       resource_type = "image")
            
            information = Recommendation.query.filter_by(damage_category = name).first()
            information_Recommendation = json.loads(information.Recommendation)
            information_causes = json.loads(information.Possible_Causes)
            #------------------------Append---------------------------------
            information_Recommendation.append(New_recommendation)
            information_causes.append(causes)
            #------------------------Add new data---------------------------------
            information.Recommendation = json.dumps(information_Recommendation)
            information.Possible_Causes = json.dumps(information_causes)
            db.session.commit()
            return jsonify({'message':'New data has been added to the predefined damage.'}),200
        else:
            cloudinary.uploader.upload(
                image,
                folder = folder_path,
                public_id = image.filename,
                resource_type = "image"
            )
            information = Recommendation(damage_category = name, 
                                         Recommendation = json.dumps([New_recommendation]),
                                         Possible_Cause = json.dumps([causes])
                                        )
            db.session.add(information)
            db.session.commit()
            return jsonify({'message':'New damage information has been added.'}),200
    else:
        return jsonify({'message':'No Data was found / Missing Data'}),400
#------------------------------------------
#This still neeed some testing
@app.route('/store_the_post/<int:user_id>',methods = ['POST'])
def store_data(user_id):
    img = request.files['image']
    types_damage = request.form.get('damage')
    #-------------------for the geotagging----------------------------
    longitude = request.form.get('longitude')
    latitude = request.form.get('latitude')
    #-------------------get the recommendation from the prediction-----
    recommended = request.form.get('Recommendation_repair')
    possible_cause = request.form.get('Possible_Cause')

    #-------------------storing the post ---------------------------
    image_path = "User_upload"
    cloudinary.uploader.upload(
        img,
        folder = image_path,
        public_id = img.filename,
        resource_type = 'image'
    )
    new_information = post_final_v2(user_id = user_id, 
                           image_path = f'https://res.cloudinary.com/dp2eydevh/{image_path}/{img.filename}',
                           types_damage = types_damage,
                           recommendation_repair = json.dumps(recommended),
                           possible_cause = json.dumps(possible_cause),
                           longitude = longitude,
                           latitude = latitude)
    db.session.add(new_information)
    db.session.commit()
    return jsonify({'message':'Post data has been store in the database and cloud'})
#------------------------------------------
#Getting all the folder name for the new_data() if the data is incorrect 
@app.route('/get_folder_name',methods = ['GET'])
def get_folder_name():
    folder = cloudinary.api.subfolders('New_Data_for_training') #This returns as a dictionary for python
    list_folder = [folder['folders'][x]['name'] for x in range(len(folder['folders']))]
    return jsonify({'message':list_folder})
#------------------------------------------
@app.route('/create_account', methods = ['POST'])
def create_account():
    first_name = request.json.get("firstName")
    last_name = request.json.get("lastName")
    email = request.json.get("email")
    if not first_name or not last_name or not email:
        return (jsonify({"message":"You must include a first name, last name and email"}),
                400,)
    new_contact = Contact(first_name=first_name,last_name=last_name,email =email)
    try:
        db.session.add(new_contact)
        db.session.commit()
    except Exception as e:
        return jsonify({"message":str(e)}), 400
    
    return jsonify({"message":"User created!"}), 201
#------------------------------------------
@app.route('/delete_account/<int:user_id>', methods = ['DELETE'])
def delete_account(user_id):
    contact = Contact.query.get(user_id)
    #it access the data based on the userid that was inputted
    if not contact:
        return jsonify({"message":"User not found"}),404
    db.session.delete(contact)
    db.session.commit()

    return jsonify({"message":"User deleted!"}),200
#------------------------------------------
#This is for testing application API
#For Deletion of the data in the database
@app.route('/testing/<int:user_id>',methods = ['DELETE'])
def testing(user_id):
    results = Recommendation.query.get(user_id)
    db.session.delete(results)
    db.session.commit()
    return jsonify({'message':'Data has been deleted'})
#------------------------------------------
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)