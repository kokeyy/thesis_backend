from config import db

class Contact(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    first_name = db.Column(db.String(80),unique=False,nullable = False)
    last_name = db.Column(db.String(80),unique = False,nullable = False)
    email = db.Column(db.String(120),unique = True,nullable = False)
    password = db.Column(db.String(120),unique = False, nullable = False)
    role = db.Column(db.String(80),unique = False,nullable = False)

    def to_json(self):
        return {
            "id":self.id,
            "first_name":self.first_name,
            "last_name":self.last_name,
            "email":self.email,
            "password":self.password,
            "role":self.role,
        }
    
class post(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    user_id = db.Column(db.Integer,unique = False, nullable = False)
    image_path = db.Column(db.String(80), unique = True, nullable = False)
    status = db.Column(db.String(80), unique = False, nullable = False)
    Severity_Damage = db.Column(db.String(80), unique = False, nullable = False)
    Severity_Score = db.Column(db.Integer, unique = False, nullable = False)
    recommendation_repair = db.Column(db.String(80), unique = False, nullable = False)
    possible_cause = db.Column(db.String(80), unique = False, nullable = False)
    latitude = db.Column(db.Float,nullable = False)
    longitude = db.Column(db.Float,nullable = False)

    def to_json(self):
        return{
            "id":self.id,
            "user_id":self.user_id,
            "status":self.status,
            "Severity_Damage":self.Severity_Damage,
            "Severity_Score":self.Severity_Score,
            "image_path":self.image_path,
            "recommendation_repair":self.recommendation_repair,
            "possible_cause": self.possible_cause,
            "latitude": self.latitude,
            "longitude":self.longitude,
    }

class Recommend_causes(db.Model):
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