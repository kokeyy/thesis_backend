from flask import request,jsonify
from Damage_classifier import get_prediction
from config import app, db
from werkzeug.utils import secure_filename
from models import Contact, Recommendation
import json


#Uploading image and files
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


#This is for new label that adds both possible cause and recommmendation
@app.route('/users_label',methods = ['POST'])
def store_label_picture():
    if(request.files['image']):
        name_damage = request.json.get('name')
        Recommendation_new = request.json.get('Recommendation')
        causes = request.json.get('Possible Cause')

        if not name_damage and not Recommendation and not causes:
            return jsonify({'message':'Information is incomplete'})
        
        if Recommendation.query.filter_by(damage_category = name_damage).first() == None or not Recommendation.query.filter_by(damage_category = name_damage).first():
            pass
    else:
        return jsonify({'message':'No picture has been included'})

#Upload image
#Add recommendation
#Add Possible Cause of the damage in the environmental


@app.route('/create_account', methods = ['POST'])
def create_account():
    pass

@app.route('/delete_account', methods = ['DELETE'])
def delete_account():
    pass

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)