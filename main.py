from flask import request,jsonify
from config import app, db
from models import Contact, Recommend_causes, post
from SVM_Model import prediction
import json
import cloudinary
import os
import cloudinary.uploader
import cloudinary.api
from cloudinary.utils import cloudinary_url
from flask_jwt_extended import jwt_required, create_access_token, get_jwt_identity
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
# This is for the home screen
@app.route('/api', methods = ['GET'])
def get_post():
    posted = post.query.all()
    return jsonify([p.to_json() for p in posted])
#------------------------------------------
@app.route('/api/get_predictions',methods = ['POST'])
def get_predictions():
    if (request.files['image']):
        file = request.files['image']
        result,score = prediction(file)
        return jsonify({
            'result':result,
            'score': score
            }),200  
    else:
        return 'No file upload',400
#Modifiying the Model once the Datasets is final
#------------------------------------------
#This is for define datasets or scope of the datasets
@app.route('/api/add_recommendation/<string:damage>',methods = ['PUT'])
def add_recommendations(damage):
    data = request.json
    information = Recommend_causes.query.filter_by(damage_category = damage).first()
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
@app.route('/api/new_data',methods = {'POST'})
def new_version_data():
    folders = cloudinary.api.subfolders("New_Data_for_training")
    all_folders = [folders['folders'][x]['name'] for x in range(len(folders['folders']))]
    image = request.files['image']
    New_recommendation = request.form.get('Recommendation')
    name = request.form.get('name')
    causes = request.form.get('Possible Cause')
    folder_path =f'New_Data_for_training/{name}'
    latitude = request.form.get('latitude')
    longitude = request.form.get('longitude')
    
    if New_recommendation and name and image and causes:
        if name in all_folders:
            #if the name is in the list only add it in the cloud in that specific name
            cloudinary.uploader.upload(image,
                                       folder = folder_path,
                                       public_id = image.filename,
                                       resource_type = "image")
            information = Recommend_causes.query.filter_by(damage_category = name).first()
            information_Recommendation = json.loads(information.Recommendation)
            information_causes = json.loads(information.Possible_Causes)
            #------------------------Append--------------------------------------
            information_Recommendation.append(New_recommendation)
            information_causes.append(causes)
            #------------------------Add new data---------------------------------
            information.Recommendation = json.dumps(information_Recommendation)
            information.Possible_Causes = json.dumps(information_causes)
            #Adding for the post after adding the new data it will be stored to the post database
            #-----------------------Add to the post database ---------------------
            #Adding it to the user_upload
            image_path = "User_upload"
            cloudinary.uploader.upload(
                image,
                folder = image_path,
                public_id = image.filename,
                resource_type = 'image'
            )
            #get a recommendation from the database
            new_information = post(
                           image_path = f'https://res.cloudinary.com/dp2eydevh/image/upload/{image.filename}',
                           types_damage = name,
                           recommendation_repair = json.dumps(information_Recommendation),
                           possible_cause = json.dumps(information_causes),
                           longitude = float(longitude),
                           latitude = float(latitude)
            )
            db.session.add(new_information)
            db.session.commit()
            return jsonify({'message':'New data has been added to the predefined damage.'}),200
        else:
            #This is new label of information of a damage
            cloudinary.uploader.upload(
                image,
                folder = folder_path,
                public_id = image.filename,
                resource_type = "image"
            )
            #Adding it to the user_upload
            image_path = "User_upload"
            cloudinary.uploader.upload(
                image,
                folder = image_path,
                public_id = image.filename,
                resource_type = 'image'
            )
            new_information = post(
                           image_path = f'https://res.cloudinary.com/dp2eydevh/image/upload/User_upload/{image.filename}',
                           types_damage = name,
                           recommendation_repair = json.dumps([New_recommendation]),
                           possible_cause = json.dumps([causes]),
                           longitude = float(longitude),
                           latitude = float(latitude)
            )
            information = Recommend_causes(damage_category = name, 
                                         Recommendation = json.dumps([New_recommendation]),
                                         Possible_Cause = json.dumps([causes])
                                        )
            db.session.add(new_information)
            db.session.add(information)
            db.session.commit()
            return jsonify({'message':'New damage information has been added.'}),200
    else:
        return jsonify({'message':'No Data was found / Missing Data'}),400
#------------------------------------------
@app.route('/api/store_the_post',methods = ['POST'])
def store_data():
    #--------------------User_iD---------------------------
    user_id = request.form.get('user_id')
    #--------------------Information Damage---------------------------
    img = request.files['image']
    damage = request.form.get('result')
    damage_score = request.form.get('severity_score')
    # -------------------for the geotagging----------------------------
    longitude = request.form.get('longitude')
    latitude = request.form.get('latitude')
    #-------------------get the recommendation from the prediction in the database-----
    information = Recommend_causes.query.filter_by(damage_category = damage).first()
    recommended = json.loads(information.Recommendation)
    possible_cause = json.loads(information.Possible_Cause)
    # -------------------storing the post ---------------------------
    image_path = "User_upload"
    cloudinary.uploader.upload(
        img,
        folder = image_path,
        public_id = img.filename,
        resource_type = 'image'
    )
    new_information = post(
                           image_path = f'https://res.cloudinary.com/dp2eydevh/image/upload/User_upload/{img.filename}',
                           user_id = int(user_id),
                           Severity_Damage = damage,
                           recommendation_repair = json.dumps(recommended),
                           possible_cause = json.dumps(possible_cause),
                           longitude = float(longitude),
                           latitude = float(latitude),
                           Severity_Score = damage_score,
                           status = 'Not Started'
    )
    db.session.add(new_information)
    db.session.commit()
    return jsonify({'message':'Post data has been store in the database and cloud'})
#------------------------------------------
#Getting all the folder name for the new_data() if the data is incorrect 
@app.route('/api/get_folder_name',methods = ['GET'])
def get_folder_name():
    folder = cloudinary.api.subfolders('New_Data_for_training') #This returns as a dictionary for python
    list_folder = [folder['folders'][x]['name'] for x in range(len(folder['folders']))]
    return jsonify({'data':list_folder})
#------------------------------------------
# @app.route('/create_account', methods = ['POST'])
# def create_account():
#     first_name = request.json.get("firstName")
#     last_name = request.json.get("lastName")
#     email = request.json.get("email")
#     if not first_name or not last_name or not email:
#         return (jsonify({"message":"You must include a first name, last name and email"}),
#                 400,)
#     new_contact = Contact(first_name=first_name,last_name=last_name,email =email)
#     try:
#         db.session.add(new_contact)
#         db.session.commit()
#     except Exception as e:
#         return jsonify({"message":str(e)}), 400
    
#     return jsonify({"message":"User created!"}), 201
#------------------------------------------
# @app.route('/delete_account/<int:user_id>', methods = ['DELETE'])
# def delete_account(user_id):
#     contact = Contact.query.get(user_id)
#     #it access the data based on the userid that was inputted
#     if not contact:
#         return jsonify({"message":"User not found"}),404
#     db.session.delete(contact)
#     db.session.commit()

#     return jsonify({"message":"User deleted!"}),200
#------------------------------------------
#This section is checking if the account is in the database
@app.route('/api/loginCheck',methods = ['POST'])
def check_account():
    email_user = request.json.get('email')
    password = request.json.get('password')
    check_email = Contact.query.filter_by(email=email_user).first()
    if not check_email:
        return jsonify({'message':"Invalid Email and Password"})
    elif check_email.email != None:
        if check_email.password == password:
            #Creates a token to make sure that you are login in the right user
            #Need to laod the role of the email
            token = create_access_token(check_email.id)
            return jsonify({
                'token':token,
                'role':check_email.role,
                'success':True
                }), 200
        else:
            return jsonify({'Message': 'Password is incorrect'})

#This is used for decoding since decoding in the frontend took so long     
@app.route('/api/decoding_token',methods = ['POST'])
@jwt_required()
def decoding_token():
    token = request.json.get('token')
    if 'Authorization' in request.headers:
        token = request.headers['Authorization'].split(" ")[1]  # "Bearer <token>"
    if not token:
        return jsonify({"message":"Token is missing!"}),401

#------------------------------------------
#This is for testing application API
#For Deletion of the data in the database
@app.route('/testing',methods = ['POST'])
def testing():
    sample = Contact(
        first_name = "Francis",
        last_name = "Matel",
        email = "sample@gmail.com",
        password = "sample",
        role = "Student"
    )
    db.session.add(sample)
    db.session.commit()
    return jsonify({'same':'same'})
#------------------------------------------
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    port = 5000
    app.run(host="0.0.0.0", port=port)