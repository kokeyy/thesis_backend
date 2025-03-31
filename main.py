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
        return jsonify({'message':'There is no data was found'})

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
                
            Upload_information = Recommendation(damage_category = name, Recommendation = New_Recommendation, Possible_Cause = causes)
            db.session.add(Upload_information)
            db.session.commit()
            return jsonify({'Message':'New Information has been added to the datasets'})
        
        #This is for the existing folder and the user want to correct or something like that
        #This is not yet Working still need adjustment
        elif information and os.path.exists(image_upload):
            file_path = os.path.join(image_upload,image.filename)
            image.save(file_path)
            information_current_recommendation = json.loads(information.Recommendation)
            information_current_recommendation.append(New_Recommendation)
            information.Recommendation = json.dumps(information_current_recommendation)
            db.session.commit()
            return jsonify({'message':'Image and information has been added'})
    else:
        return jsonify({'Message':'Information is not Complete'})
#------------------------------------------
@app.route('/create_account', methods = ['POST'])
def create_account():
    pass
#------------------------------------------
@app.route('/delete_account', methods = ['DELETE'])
def delete_account():
    pass
#------------------------------------------
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)


