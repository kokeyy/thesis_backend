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
    return jsonify({'message':'has been addded'})

#------------------------------------------
#This is for new label that adds both possible cause and recommmendation
#NOT TESTED YET SO MANY CHANGES NEEDED
@app.route('/users_label',methods = ['POST'])
def store_label_picture():
    name = request.form.get('name')
    new_recommendation = request.form.get('Recommendation')
    causes = request.form.get('Possible Cause')
    image = request.files['image']
    if(image):
        file = request.files['image']
        if not name:
            return jsonify({'message':'No damage category was added'})
        image_upload = os.path.join(app.config['UPLOAD_FOLDER'],name)
        #This section if the category is not in the datasets and the file is not existed it adds new information
        if not Recommendation.query.filter_by(damage_category = name).first() and not os.path.exists(image_upload):
            os.makedirs(image_upload)
            file_path = os.path.join(image_upload,file.filename)
            file.save(file_path)
                
            Upload_information = Recommendation(damage_category = name, Recommendation = new_recommendation, Possible_Cause = causes)
            db.session.add(Upload_information)
            db.session.commit()
            return jsonify({'message':'The new image and information has been uploaded'})
        
        else: #if the folder existed because of file name is not correct
            file_path = os.path.join(image_upload,file.filename)
            file.save(file_path)
            information = Recommendation.query.filter_by(damage_category = name).first()
            information_current_recommendation = json.loads(information.Recommendation)
            information_current_recommendation.append(new_recommendation)
            information.Recommendation = json.dumps(information_current_recommendation)
            db.session.commit()
            return jsonify({'message':'Image and information has been added'})
    else:
        return jsonify({'message':'No picture has been included'})

#Upload image
#Add recommendation
#Add Possible Cause of the damage in the environmental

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