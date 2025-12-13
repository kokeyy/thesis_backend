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
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)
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
        return jsonify({
            'result':result,
            'score': probability,
            'severity':severity,
            'severity_score': sev_score,
        }),200
    else:
        return 'No file upload',400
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
        PROMPT = f"""
        You are an expert building maintenance advisor.

        Damage type detected: {damage}

        Please provide:
        1. Recommended repair action.
        2. Possible negative effects if the damage is not fixed.

        Output ONLY in JSON format:
        {{
        "recommendation": "text",
        "possible_effects_if_not_fixed": "text"
        }}
        """
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": PROMPT}]
        )
        result_text = response.choices[0].message.content
        gpt_output = json.loads(result_text)
        actor = recommend_actions_with_actor(damage)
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
                            recommendation_repair =gpt_output['recommendation'],
                            possible_cause = gpt_output['possible_effects_if_not_fixed'],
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