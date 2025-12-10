from flask import request,jsonify
from config import app, db
from models import Contact, post
# from dump_codes.SVM_Model import prediction
from Model_CNN import prediction
import json
import cloudinary
import cloudinary.uploader
import cloudinary.api
from cloudinary.utils import cloudinary_url
from flask_jwt_extended import jwt_required, create_access_token, get_jwt_identity
import jwt
from Recommendation_system import recommend_actions_with_actor
import numpy as np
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

        result,probability,severity,sev_score = prediction(file)
        print(result)
        print(probability)
        print(severity)
        print(sev_score)
        return jsonify({
            'result':result,
            'score': probability,
            'severity':severity,
            'severity_score': sev_score
        }),200

    else:
        return 'No file upload',400
#------------------------------------------
#This is for define datasets or scope of the datasets
# @app.route('/api/add_recommendation/<string:damage>',methods = ['PUT'])
# def add_recommendations(damage):
#     data = request.json
#     information = Recommend_causes.query.filter_by(damage_category = damage).first()
#     if not information or not data.get('recommendation'):
#         return jsonify({'message':'There is no data was found'}),400

#     information_current_recommendation = json.loads(information.Recommendation)
#     information_current_recommendation.append(data.get('recommendation'))
#     information.Recommendation = json.dumps(information_current_recommendation)
 
#     db.session.commit()
#     return jsonify({'message':'has been addded'}),200
#------------------------------------------
#New Version of uploading image
#This is working need improvement if needed
# @app.route('/api/new_data', methods=['POST'])
# def new_version_data():
#     try:
#         folders = cloudinary.api.subfolders("New_Data_for_training")
#         print('sample1')

#         all_folders = [folders['folders'][x]['name'] for x in range(len(folders['folders']))]
#         image = request.files['image']
#         print('sample1')

#         New_recommendation = request.form.get('Recommendation')
#         name = request.form.get('damage')
#         severity = request.form.get('severity')
#         causes = request.form.get('possiblecause')
#         print('sample1')

#         folder_path = f'New_Data_for_training/{name}'

#         latitude = request.form.get('latitude')
#         longitude = request.form.get('longitude')

#         user_id = request.form.get('token')
#         decoding_user_id = ""
#         user_id_final_new = 1

#         if user_id:
#             try:
#                 decoding_user_id = jwt.decode(user_id, app.config["JWT_SECRET_KEY"], algorithms=['HS256'])
#                 user_id_final_new = int(decoding_user_id.get("sub"))
#             except Exception as e:
#                 print("JWT decode error:", e)

#         print('sample1')
#         print(image)

#         if New_recommendation and name and image and causes:
#             if name in all_folders:
#                 try:
#                     print('sample1')
#                     cloudinary.uploader.upload(
#                         image,
#                         folder=folder_path,
#                         public_id=image.filename,
#                         resource_type="image"
#                     )
#                     print('sample1')

#                     information = Recommend_causes.query.filter_by(damage_category=name).first()
#                     information_Recommendation = json.loads(information.Recommendation)
#                     information_causes = json.loads(information.Possible_Cause)
#                     print('Sample1')

#                     information_Recommendation.append(New_recommendation)
#                     information_causes.append(causes)
#                     print('Sample1')

#                     information.Recommendation = json.dumps(information_Recommendation)
#                     information.Possible_Cause = json.dumps(information_causes)

#                     image_path = "User_upload"
#                     print("Sample1")
#                     image.seek(0)

#                     cloudinary.uploader.upload(
#                         image,
#                         folder=image_path,
#                         public_id=image.filename,
#                         resource_type='image'
#                     )
#                     print("Sample1")

#                     new_information = post(
#                         image_path=f'https://res.cloudinary.com/dp2eydevh/image/upload/User_upload/{image.filename}.jpg',
#                         Type=name,
#                         recommendation_repair=json.dumps(information_Recommendation),
#                         possible_cause=json.dumps(information_causes),
#                         longitude=float(longitude),
#                         latitude=float(latitude),
#                         status='In Progress',
#                         Severity=severity,
#                         user_id=user_id_final_new
#                     )
#                     db.session.add(new_information)
#                     db.session.commit()

#                     return jsonify({'message': 'New data has been added to the predefined damage.'}), 200
#                 except Exception as e:
#                     print("Error while adding new predefined data:", e)
#                     return jsonify({'message': 'Internal Server Error', 'error': str(e)}), 500

#             elif name not in all_folders:
#                 try:
#                     cloudinary.uploader.upload(
#                         image,
#                         folder=folder_path,
#                         public_id=image.filename,
#                         resource_type="image"
#                     )
#                     image_path = "User_upload"
#                     print("Sample2")
#                     image.seek(0)
#                     cloudinary.uploader.upload(
#                         image,
#                         folder=image_path,
#                         public_id=image.filename,
#                         resource_type='image'
#                     )
#                     print("Sample2")

#                     new_information = post(
#                         image_path=f'https://res.cloudinary.com/dp2eydevh/image/upload/User_upload/{image.filename}.jpg',
#                         Type= name,
#                         recommendation_repair=json.dumps([New_recommendation]),
#                         possible_cause=json.dumps([causes]),
#                         longitude=float(longitude),
#                         latitude=float(latitude),
#                         user_id=user_id_final_new,
#                         status="In Progress",
#                         Severity=severity,
#                     )

#                     information = Recommend_causes(
#                         damage_category=name,
#                         Recommendation=json.dumps([New_recommendation]),
#                         Possible_Cause=json.dumps([causes])
#                     )

#                     db.session.add(new_information)
#                     db.session.add(information)
#                     db.session.commit()

#                     return jsonify({'message': 'New damage information has been added.'}), 200
#                 except Exception as e:
#                     print("Error while adding new damage info:", e)
#                     return jsonify({'message': 'Internal Server Error', 'error': str(e)}), 500
#         else:
#             return jsonify({'message': 'No Data was found / Missing Data'}), 400

#     except Exception as e:
#         print("Main error in /api/new_data:", e)
#         return jsonify({'message': 'Internal Server Error', 'error': str(e)}), 500
#------------------------------------------
@app.route('/api/store_the_post',methods = ['POST'])
def store_data():
    try:
        # severity = ['Minor',"Moderate","Severe"]
        #--------------------User_iD---------------------------
        user_id = request.form.get('token')
        decoding_user_id = ""
        user_id_final = ""
        #Convert it before proceeding to process
        if user_id:
            decoding_user_id = jwt.decode(user_id,app.config["JWT_SECRET_KEY"],algorithms=['HS256'])
            user_id_final = int(decoding_user_id.get("sub"))
        print(user_id_final)
        #--------------------Information Damage---------------------------
        img = request.files['image']
        damage = request.form.get('result')
        damage_score = request.form.get('severity')
        # -------------------for the geotagging----------------------------
        longitude = request.form.get('longitude')
        latitude = request.form.get('latitude')
        #-------------------get the recommendation from the prediction in the database-----
        # temp_damage = damage.split()
        # print(temp_damage)
        # final_damage_name = ""
        # for damage_severity in severity:
        #     if damage_severity in temp_damage:
        #         temp_damage.remove(damage_severity)
        # final_damage_name = " ".join(temp_damage)
        # information = Recommend_causes.query.filter_by(damage_category = final_damage_name).first()
        # recommended = json.loads(information.Recommendation)
        # possible_cause = json.loads(information.Possible_Cause)
        recommended, possible_cause, actor = recommend_actions_with_actor(damage)
        # -------------------storing the post ---------------------------
        image_path = "User_upload"
        cloudinary.uploader.upload(
            img,
            folder = image_path,
            public_id = img.filename,
            resource_type = 'image'
        )
        new_information = post(
                            image_path = f'https://res.cloudinary.com/dp2eydevh/image/upload/w_400,q_auto,f_auto/User_upload/{img.filename}.jpg',
                            user_id = int(user_id_final),
                            Type = damage,
                            recommendation_repair = json.dumps(recommended),
                            possible_cause = json.dumps(possible_cause),
                            role_action = actor,
                            longitude = float(longitude),
                            latitude = float(latitude),
                            Severity= damage_score,
                            status = 'In Progress',
                            link_complete = 'None',
        )
        db.session.add(new_information)
        db.session.commit()
        return jsonify({'message':'Post data has been store in the database and cloud'}),200
    except Exception as e:
        import traceback
        db.session.rollback()
        return jsonify({'message': str(e), 'trace': traceback.format_exc()}),500   
#------------------------------------------
#Getting all the folder name for the new_data() if the data is incorrect 
@app.route('/api/get_folder_name',methods = ['GET'])
def get_folder_name():
    folder = cloudinary.api.subfolders('New_Data_for_training') #This returns as a dictionary for python
    list_folder = [folder['folders'][x]['name'] for x in range(len(folder['folders']))]
    data_dictionary = []
    for number_range in range(len(list_folder)):
        temp_dict = {}
        temp_dict['keys'] = number_range
        temp_dict['value'] = list_folder[number_range]
        data_dictionary.append(temp_dict)
    print(data_dictionary)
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
            token = create_access_token(identity = str(check_email.id))
            return jsonify({
                'token':token,
                'role':check_email.role,
                'success':True
                }), 200
        else:
            return jsonify({'Message': 'Password is incorrect'})
#------------------------------------------
# This is for testing application API
# For Deletion of the data in the database
@app.route('/testing',methods = ['POST'])
def testing():
    sample = Contact(
        first_name = "Francis",
        last_name = "Matel",
        email = "Admin@gmail.com",
        password = "sample",
        role = "Admin"
    )
    db.session.add(sample)
    db.session.commit()
    return jsonify({'same':'same'})
#------------------------------------------
@app.route('/api/delete_post', methods = ['DELETE'])
def delete_post():
    id_post = request.json.get('id')
    post_id = post.query.filter_by(id = id_post).first()

    if not post_id:
        return jsonify({"Message":"No Post has not been found!"})
    
    db.session.delete(post_id)
    db.session.commit()
    return jsonify({'Message':'The post has been deleted!'})
#------------------------------------------
#This is for the status change
@app.route('/api/statuschange', methods = ['POST'])
def statusChange():
    status = request.form.get('status')
    id_post = request.form.get('id')

    img = request.files['complete_image']
    link_cloud = f'https://res.cloudinary.com/dp2eydevh/image/upload/w_400,q_auto,f_auto/proof_complete/{img.filename}.jpg'
    image_path = "proof_complete"
    #Storing the image in database
    cloudinary.uploader.upload(
        img,
        folder = image_path,
        public_id = img.filename,
        resource_type = 'image'
    )
    #Storing the link of complete proof image
    post_changes = post.query.filter_by(id = id_post).first()
    post_changes.link_complete = link_cloud
    post_changes.status = status
    db.session.commit()
    return jsonify({'Message':'The Status has been Changed!'})
with app.app_context():
    db.create_all()

if __name__ == "__main__":
    port = 5000
    app.run(host="0.0.0.0", port=port)