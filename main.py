from flask import request,jsonify
from Damage_classifier import get_prediction
from config import app, db
from werkzeug.utils import secure_filename
from models import Contact, Recommendation
import json
import os


#Uploading image and files
folder = 'Datasets/New_datasets'
app.config["UPLOAD_FOLDER"] = folder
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
#Upload image
#Add recommendation
#Add Possible Cause of the damage in the environmental
#------------------------------------------
#This is for datasets or image that has wrong prediction and stores new data for image
@app.route('/user_label_v2',methods = ['POST'])
def new_data():
    image = request.files['image']
    name = request.form.get('name')
    New_Recommendation = request.form.get('Recommendation')
    causes = request.form.get('Possible Cause')
    if image and name and New_Recommendation and causes:
        information = Recommendation.query.filter_by(damage_category = name).first()
        image_upload = os.path.join(app.config['UPLOAD_FOLDER'],name)

        #This is for the path that has not been exist in the datasets and database
        #This is working!
        if  not information and not os.path.exists(image_upload):
            os.makedirs(image_upload)
            file_path = os.path.join(image_upload,image.filename)
            image.save(file_path)
                
            Upload_information = Recommendation(damage_category = name, Recommendation = json.dumps([New_Recommendation]), Possible_Cause = causes)
            db.session.add(Upload_information)
            db.session.commit()
            return jsonify({'Message':'New Information has been added to the datasets'}),200
        
        #This is for the existing folder and the user want to correct or something like that
        #This Working will adjust if needed to the client server
        elif information and os.path.exists(image_upload):
            file_path = os.path.join(image_upload,image.filename) #It uploads the image in here
            image.save(file_path)
            if isinstance(json.loads(information.Recommendation),list):
                information_current_recommendation = json.loads(information.Recommendation)
                information_current_recommendation.append(New_Recommendation)
                information.Recommendation = json.dumps(information_current_recommendation)
                db.session.commit()
                return jsonify({'message':'Image and Information has been added'}),200
    else:
        return jsonify({'Message':'Information is not Complete'}),400
#------------------------------------------
#Getting all the folder name for the new_data() if the data is incorrect 
@app.route('/get_folder_name',methods = ['GET'])
def get_folder_name():
    folder_name = os.listdir(folder)
    return jsonify({'Folder Names':folder_name})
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
@app.route('/testing',methods = ['GET'])
def testing():
    information = Recommendation.query.get(10)
    db.session.delete(information)
    db.session.commit()
    return 'DONE'

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)


