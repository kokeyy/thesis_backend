from config import db

class Contact(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    first_name = db.Column(db.String(80),unique=False,nullable = False)
    last_name = db.Column(db.String(80),unique = False,nullable = False)
    email = db.Column(db.String(120),unique = True,nullable = False)

    def to_json(self):
        return {
            "id":self.id,
            "firstName":self.first_name,
            "lastName":self.last_name,
            "email":self.email,
        }
    
class post_final_v2(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    user_id = db.Column(db.Integer,unique = False, nullable = False)
    image_path = db.Column(db.String(80), unique = True, nullable = False)
    types_damage = db.Column(db.String(80), unique = False, nullable = False)
    recommendation_repair = db.Column(db.String(80), unique = False, nullable = False)
    possible_cause = db.Column(db.String(80), unique = False, nullable = False)
    latitude = db.Column(db.Float,nullable = False)
    longitude = db.Column(db.Float,nullable = False)

    def to_json(self):
        return{
            "id":self.id,
            "user_id":self.user_id,
            "image_path":self.image_path,
            "types_damage":self.types_damage,
            "recommendation_repair":self.recommendation_repair,
            "possible_cause": self.possible_cause
    }


class prototype_post(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    image_path = db.Column(db.String(80), unique = True, nullable = False)
    types_damage = db.Column(db.String(80), unique = False, nullable = False)
    recommendation_repair = db.Column(db.String(80), unique = False, nullable = False)
    possible_cause = db.Column(db.String(80), unique = False, nullable = False)
    latitude = db.Column(db.Float,nullable = False)
    longitude = db.Column(db.Float,nullable = False)


    def to_json(self):
        return{
            "id":self.id,
            "image_path":self.image_path,
            "types_damage":self.types_damage,
            "recommendation_repair":self.recommendation_repair,
            "possible_cause": self.possible_cause
        }

class Recommendation(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    damage_category = db.Column(db.String(80),unique = False, nullable = False)
    Recommendation = db.Column(db.String(250),unique = False, nullable = False)
    Possible_Cause = db.Column(db.String(250),unique = False, nullable = False)

    def to_json(self):
        return {
            "id":self.id,
            "damage_category":self.damage_category,
            "Recommendation":self.Recommendation,
            "Possible_Cause":self.Possible_Cause
        }